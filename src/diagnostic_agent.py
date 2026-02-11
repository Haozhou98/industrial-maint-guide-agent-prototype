"""
P6 Diagnostic Agent — Main Orchestrator (Goal 6)

Coordinates all components:
  - ErrorRanker (Goal 4) for error identification
  - Evidence requirements (Goal 5) for systematic evidence gathering
  - Dialogue templates (Goal 3) for structured conversation flow
  - Conversation state tracking

Design: Template-based responses (no LLM dependency). The agent uses
structured data and deterministic logic to generate responses. An LLM
can be plugged in later for more natural phrasing.
"""

import json
import re
from pathlib import Path

from error_ranker import ErrorRanker
from conversation_state import ConversationState, PHASE_NAMES


class DiagnosticAgent:
    """Orchestrates diagnostic dialogue for CP-AM-MAG equipment errors.

    Flows through 5 phases:
      1. Greeting & Context
      2. Observation Collection (+ error ranking)
      3. Evidence Gathering (sensor + physical checks)
      4. Hypothesis Confirmation
      5. Guided Resolution
    """

    def __init__(self, error_jsonl_path: str, evidence_json_path: str,
                 llm_rephraser=None):
        """Initialize agent with all knowledge bases.

        Args:
            error_jsonl_path: Path to p6_errors_structured.jsonl (Goal 1)
            evidence_json_path: Path to p6_evidence_requirements.json (Goal 5)
            llm_rephraser: Optional LLMRephraser for natural language responses.
        """
        self.ranker = ErrorRanker(error_jsonl_path)
        self.errors = {e["error_id"]: e for e in self.ranker.errors}
        self.evidence_reqs = self._load_evidence_requirements(evidence_json_path)
        self.state = ConversationState()
        self._rephraser = llm_rephraser

    def _load_evidence_requirements(self, path: str) -> dict:
        """Load evidence requirements keyed by error_id."""
        with open(path, "r") as f:
            data = json.load(f)
        return {entry["error_id"]: entry for entry in data}

    def start_conversation(self) -> str:
        """Begin diagnostic conversation (Phase 1: Greeting)."""
        self.state = ConversationState()
        self.state.set_phase(1)
        greeting = (
            "I can help you troubleshoot that. "
            "Which CP-F equipment module is showing the problem?"
        )
        greeting = self._maybe_rephrase(greeting)
        self.state.add_agent_response(greeting)
        return greeting

    def process_operator_input(self, operator_text: str) -> dict:
        """Process operator input and return agent response.

        Main loop: receives operator text, updates state, decides
        next action, generates response.

        Args:
            operator_text: What the operator said.

        Returns:
            dict with agent_response, current_phase, and state info.
        """
        self.state.add_operator_input(operator_text)
        text_lower = operator_text.lower()

        # Phase 1 → 2: If operator mentions system or error, advance
        if self.state.phase == 1:
            return self._handle_phase1(text_lower)

        # Phase 2: Observation → Rank errors
        if self.state.phase == 2:
            return self._handle_phase2(text_lower)

        # Phase 3: Evidence gathering
        if self.state.phase == 3:
            return self._handle_phase3(text_lower)

        # Phase 4: Hypothesis confirmation
        if self.state.phase == 4:
            return self._handle_phase4(text_lower)

        # Phase 5: Resolution — check if operator confirms fix
        if self.state.phase == 5:
            return self._handle_phase5(text_lower)

        return self._make_response("I'm not sure what happened. Can you describe the problem again?")

    def _handle_phase1(self, text: str) -> dict:
        """Phase 1: Greeting. Extract system info, advance to observation."""
        # Try ranking immediately — operator may have given enough info
        candidates = self.ranker.rank_errors(text, top_k=3)
        self.state.error_candidates = candidates

        if candidates[0].confidence >= 0.50:
            # Enough info to identify error — skip to evidence gathering
            self.state.set_phase(3)
            self.state.confirmed_error_id = candidates[0].error_id
            return self._ask_first_evidence_question(candidates[0])

        if candidates[0].confidence >= 0.20:
            # Some signal — move to observation for more detail
            self.state.set_phase(2)
            response = (
                "I see. Can you read me the exact error message "
                "on the HMI screen? The red banner text will help me "
                "identify the issue quickly."
            )
        else:
            # Very little info — stay in greeting/context
            self.state.set_phase(2)
            response = (
                "Can you tell me what you're seeing on the "
                "CP-AM-MAG right now? Is there an error message "
                "on the HMI screen?"
            )

        self.state.add_agent_response(response)
        return self._make_response(response)

    def _handle_phase2(self, text: str) -> dict:
        """Phase 2: Observation. Rank errors based on accumulated input."""
        # Combine all operator inputs for better ranking
        all_input = " ".join(self.state.operator_inputs)
        candidates = self.ranker.rank_errors(all_input, top_k=3)
        self.state.error_candidates = candidates

        if candidates[0].confidence >= 0.40:
            # Confident enough — move to evidence gathering
            self.state.set_phase(3)
            self.state.confirmed_error_id = candidates[0].error_id
            return self._ask_first_evidence_question(candidates[0])

        # Still not enough — ask for the HMI message specifically
        response = (
            "I need a bit more information. Can you walk up to the "
            "HMI screen and read me the exact text of the error message? "
            "It's usually a red banner at the top."
        )
        self.state.add_agent_response(response)
        return self._make_response(response)

    def _handle_phase3(self, text: str) -> dict:
        """Phase 3: Evidence Gathering. Collect and interpret evidence."""
        error_id = self.state.confirmed_error_id
        if not error_id:
            # Shouldn't happen, but recover gracefully
            self.state.set_phase(2)
            return self._handle_phase2(text)

        error = self.errors[error_id]
        ev_reqs = self.evidence_reqs[error_id]

        # Parse operator's response to identify evidence
        self._interpret_evidence(text, error_id, ev_reqs)

        # Check if we have enough evidence
        collected_ids = set(self.state.evidence_collected.keys())
        mandatory_ids = set(ev_reqs["evidence_sufficiency"]["minimum_mandatory"])

        # We always have EV-xxx-01 (HMI confirmation) from ranking
        hmi_ev_id = f"EV-{error_id[-3:]}-01"
        if hmi_ev_id not in collected_ids:
            self.state.record_evidence(hmi_ev_id, "confirmed_via_ranking")
            collected_ids.add(hmi_ev_id)

        remaining = mandatory_ids - collected_ids
        if not remaining:
            # All evidence collected — determine root cause and move to resolution
            root_cause = self._determine_root_cause(error_id)
            self.state.confirmed_root_cause = root_cause
            self.state.set_phase(5)  # Skip phase 4 when evidence is clear
            return self._deliver_resolution(error_id, root_cause)

        # Ask for next evidence item
        return self._ask_next_evidence(error_id, ev_reqs, remaining)

    def _handle_phase4(self, text: str) -> dict:
        """Phase 4: Hypothesis confirmation."""
        # Check if operator confirms
        if self._text_indicates_confirmation(text):
            self.state.set_phase(5)
            error_id = self.state.confirmed_error_id
            root_cause = self.state.confirmed_root_cause
            return self._deliver_resolution(error_id, root_cause)

        if self._text_indicates_denial(text):
            # Operator disagrees — go back to evidence
            self.state.set_phase(3)
            response = (
                "Let me re-check. Can you describe what you see right now "
                "at the carrier and on the I/O module?"
            )
            self.state.add_agent_response(response)
            return self._make_response(response)

        # Ambiguous — restate hypothesis
        root_cause = self.state.confirmed_root_cause
        response = (
            f"Just to confirm — based on what you've told me, "
            f"the issue appears to be: {root_cause}. "
            f"Does that match what you're seeing?"
        )
        self.state.add_agent_response(response)
        return self._make_response(response)

    def _handle_phase5(self, text: str) -> dict:
        """Phase 5: Resolution. Check if operator confirms fix worked."""
        # Check for new-session request first
        if self._text_indicates_new_session(text):
            response = (
                "Sure, we can move on. "
                "Tell me about the new issue, or type 'new' to start a fresh session."
            )
            self.state.add_agent_response(response)
            return self._make_response(response, status="new_session_offered")

        # Exact keyword match
        if self._text_indicates_confirmation(text) or self._text_indicates_success(text):
            return self._complete_conversation()

        # Fuzzy match on key success/confirmation words for typo tolerance
        fuzzy_targets = [
            "confirmed", "resolved", "fixed", "working", "cleared",
            "sorted", "done", "thanks",
        ]
        if any(self._fuzzy_match(text, kw) for kw in fuzzy_targets):
            return self._complete_conversation()

        if self._text_indicates_failure(text):
            response = (
                "Let's troubleshoot. Can you re-check the physical state "
                "and the sensor LED? Tell me what you see now."
            )
            self.state.set_phase(3)
            self.state.add_agent_response(response)
            return self._make_response(response)

        # Operator may be describing progress — encourage
        response = "Let me know once you've completed the steps and whether the error clears."
        self.state.add_agent_response(response)
        return self._make_response(response)

    def _complete_conversation(self) -> dict:
        """Mark conversation as successfully complete."""
        response = (
            "Glad to hear it's working again. "
            "Let me know if anything else comes up."
        )
        self.state.set_phase(5)
        self.state.add_agent_response(response)
        return self._make_response(response, status="complete")

    # ------------------------------------------------------------------
    # Evidence interpretation
    # ------------------------------------------------------------------

    def _interpret_evidence(self, text: str, error_id: str, ev_reqs: dict) -> None:
        """Parse operator text to identify evidence items."""
        suffix = error_id[-3:]  # "001", "002", "003"
        sensor_map = {"001": "bg7", "002": "bg8", "003": "bg5"}
        sensor = sensor_map[suffix]

        # Check for sensor LED status mention
        sensor_ev_id = f"EV-{suffix}-03"
        if sensor_ev_id not in self.state.evidence_collected:
            if self._text_mentions_sensor_off(text, sensor):
                self.state.record_evidence(sensor_ev_id, "off")
            elif self._text_mentions_sensor_on(text, sensor):
                self.state.record_evidence(sensor_ev_id, "on")

        # Check for physical observation
        physical_ev_id = f"EV-{suffix}-02"
        if physical_ev_id not in self.state.evidence_collected:
            phys = self._interpret_physical_state(text, error_id)
            if phys:
                self.state.record_evidence(physical_ev_id, phys)

        # Contextual fallback: if physical evidence is already collected but
        # sensor is still missing, accept bare "on"/"off" as the sensor answer
        # (the agent just asked specifically about the LED)
        if (sensor_ev_id not in self.state.evidence_collected
                and physical_ev_id in self.state.evidence_collected):
            bare = self._bare_sensor_answer(text)
            if bare:
                self.state.record_evidence(sensor_ev_id, bare)

    def _text_mentions_sensor_off(self, text: str, sensor: str) -> bool:
        """Check if text mentions a sensor LED being OFF."""
        patterns = [
            f"{sensor} is off", f"{sensor} off", f"{sensor} led off",
            f"{sensor} light is off", f"{sensor} not on", f"{sensor} not lit",
            f"{sensor} led is off", f"{sensor} is dark",
            f"{sensor} is no", f"{sensor} no",
        ]
        return any(p in text for p in patterns)

    def _text_mentions_sensor_on(self, text: str, sensor: str) -> bool:
        """Check if text mentions a sensor LED being ON."""
        patterns = [
            f"{sensor} is on", f"{sensor} on", f"{sensor} led on",
            f"{sensor} light is on", f"{sensor} lit", f"{sensor} led is on",
        ]
        return any(p in text for p in patterns)

    def _bare_sensor_answer(self, text: str) -> str:
        """Interpret a short direct answer about sensor LED on/off.

        Used as fallback when physical evidence is already collected and
        the operator replies to "is the LED on or off?" without repeating
        the sensor name (e.g. just "ON", "it's off", "no").

        Returns: "on", "off", or "" if unclear.
        """
        stripped = text.strip().rstrip(".!,").lower()
        on_answers = [
            "on", "it's on", "its on", "is on", "it is on",
            "yes it's on", "led is on", "led on", "lit",
        ]
        off_answers = [
            "off", "it's off", "its off", "is off", "it is off",
            "no", "nope", "not on", "led is off", "led off",
        ]
        if stripped in on_answers:
            return "on"
        if stripped in off_answers:
            return "off"
        # Short responses (<=3 words) — check for "on"/"off" keyword
        words = stripped.split()
        if len(words) <= 3:
            if "on" in words and "off" not in words and "not" not in words:
                return "on"
            if "off" in words:
                return "off"
        return ""

    def _interpret_physical_state(self, text: str, error_id: str) -> str:
        """Determine physical state from operator description.

        Returns: "present", "absent", "partial", or "" if unclear.
        """
        if error_id == "CP-AM-MAG-001":
            # Pallet presence
            absent_kws = ["no pallet", "empty", "nothing", "missing", "no,", "not there",
                          "carrier is empty", "completely empty", "gone"]
            present_kws = ["pallet is there", "loaded", "i see a pallet", "yes",
                           "pallet on it", "pallet is on", "definitely there",
                           "there is a pallet", "i loaded"]
        elif error_id == "CP-AM-MAG-002":
            # Workpiece presence
            present_kws = ["part on", "workpiece", "cover on", "something on",
                           "yes", "there is", "front cover", "part there",
                           "shouldn't be there"]
            absent_kws = ["no part", "nothing on", "clear", "empty", "no,",
                          "completely clear", "clean pallet", "nothing there"]
        elif error_id == "CP-AM-MAG-003":
            # Magazine contents
            absent_kws = ["empty", "no parts", "nothing in", "out of",
                          "completely empty", "zero", "none"]
            present_kws = ["parts", "loaded", "refilled", "workpieces",
                           "just filled", "yes", "some in there"]
        else:
            return ""

        partial_kws = ["partial", "tilted", "hanging", "jammed", "stuck",
                       "not fully", "crooked", "kind of"]

        if any(k in text for k in partial_kws):
            return "partial"
        if any(k in text for k in absent_kws):
            return "absent"
        if any(k in text for k in present_kws):
            return "present"
        return ""

    def _determine_root_cause(self, error_id: str) -> str:
        """Determine root cause from collected evidence.

        Cross-references physical state + sensor state to identify
        the correct root cause from Goal 1 data.
        """
        suffix = error_id[-3:]
        physical_ev = self.state.evidence_collected.get(f"EV-{suffix}-02", "")
        sensor_ev = self.state.evidence_collected.get(f"EV-{suffix}-03", "")
        error = self.errors[error_id]

        if error_id == "CP-AM-MAG-001":
            if physical_ev == "absent" and sensor_ev == "off":
                return "BG7-01"  # Missing pallet
            if physical_ev in ("present", "partial") and sensor_ev == "off":
                return "BG7-02"  # Sensor fault
        elif error_id == "CP-AM-MAG-002":
            if physical_ev in ("present", "partial") and sensor_ev == "on":
                return "BG8-01"  # Part present
            if physical_ev == "absent" and sensor_ev == "on":
                return "BG8-02"  # Sensor false positive
        elif error_id == "CP-AM-MAG-003":
            if physical_ev == "absent" and sensor_ev == "off":
                return "BG5-01"  # Magazine empty
            if physical_ev in ("present", "partial") and sensor_ev == "off":
                return "BG5-02"  # Sensor fault

        # Fallback: use high-likelihood cause
        return error["root_causes"][0]["cause_id"]

    # ------------------------------------------------------------------
    # Response generation
    # ------------------------------------------------------------------

    def _ask_first_evidence_question(self, candidate) -> dict:
        """After identifying an error, ask first evidence question."""
        error_id = candidate.error_id
        error = self.errors[error_id]
        ev_reqs = self.evidence_reqs[error_id]

        # HMI already confirmed via ranking; record it
        hmi_ev_id = f"EV-{error_id[-3:]}-01"
        self.state.record_evidence(hmi_ev_id, "confirmed_via_ranking")

        # Ask combined physical + sensor check
        suffix = error_id[-3:]
        sensor_map = {"001": "BG7", "002": "BG8", "003": "BG5"}
        sensor_tag = sensor_map[suffix]

        if error_id == "CP-AM-MAG-001":
            response = (
                f"That's the '{error['error_name']}' error. "
                f"Can you check two things: (1) Is there a pallet on the carrier? "
                f"And (2) is the {sensor_tag} LED on the I/O module on or off?"
            )
        elif error_id == "CP-AM-MAG-002":
            response = (
                f"That's the '{error['error_name']}' error. "
                f"Can you check: (1) Is there a workpiece (front cover) on the pallet? "
                f"And (2) is the {sensor_tag} LED on the I/O module on or off?"
            )
        elif error_id == "CP-AM-MAG-003":
            response = (
                f"That's the '{error['error_name']}' error. "
                f"Can you check: (1) Are there any parts in the magazine slots? "
                f"And (2) is the {sensor_tag} LED on the I/O module on or off?"
            )
        else:
            response = "Can you describe what you see at the equipment?"

        self.state.add_agent_response(response)
        return self._make_response(response)

    def _ask_next_evidence(self, error_id: str, ev_reqs: dict, remaining: set) -> dict:
        """Ask for the next missing evidence item."""
        for req in ev_reqs["evidence_requirements"]:
            if req["evidence_id"] in remaining:
                response = req["question"]
                self.state.add_agent_response(response)
                return self._make_response(response)

        # Fallback
        response = "Can you describe what you see at the equipment right now?"
        self.state.add_agent_response(response)
        return self._make_response(response)

    def _deliver_resolution(self, error_id: str, root_cause_id: str) -> dict:
        """Generate resolution steps for the confirmed root cause."""
        error = self.errors[error_id]

        # Find matching resolution
        resolution = None
        for res in error["resolutions"]:
            if res["root_cause_ref"] == root_cause_id:
                resolution = res
                break

        if not resolution:
            # Fallback to first resolution
            resolution = error["resolutions"][0]

        # Format steps
        steps_text = "\n".join(
            f"{i}. {step}" for i, step in enumerate(resolution["steps"], 1)
        )
        response = (
            f"I've identified the issue: {resolution['root_cause']}. "
            f"Here's how to fix it:\n\n{steps_text}\n\n"
            f"Let me know once you've completed these steps."
        )

        self.state.add_agent_response(response)
        return self._make_response(response, status="resolution_delivered")

    # ------------------------------------------------------------------
    # Text analysis helpers
    # ------------------------------------------------------------------

    def _text_indicates_confirmation(self, text: str) -> bool:
        kws = ["yes", "correct", "right", "that's it", "sounds right",
               "makes sense", "confirmed", "exactly", "yep", "yeah",
               "sure", "ok", "okay", "absolutely", "affirmative",
               "that's correct", "you got it", "spot on"]
        return any(k in text for k in kws)

    def _text_indicates_denial(self, text: str) -> bool:
        kws = ["no", "wrong", "incorrect", "that's not", "actually",
               "wait", "not right"]
        return any(k in text for k in kws)

    def _text_indicates_success(self, text: str) -> bool:
        kws = ["working", "fixed", "running", "cleared", "resumed",
               "done", "it worked", "back to normal", "error gone",
               "works", "running again", "resolved", "sorted",
               "all good", "thank you", "thanks", "good to go",
               "that did it", "problem solved", "issue resolved",
               "error resolved", "no more error"]
        return any(k in text for k in kws)

    def _text_indicates_failure(self, text: str) -> bool:
        kws = ["still broken", "didn't work", "same error", "still showing",
               "not working", "failed", "error came back"]
        return any(k in text for k in kws)

    def _text_indicates_new_session(self, text: str) -> bool:
        """Check if operator wants to move to a different topic."""
        kws = ["new issue", "different problem", "another question",
               "new error", "start over", "different error",
               "something else", "another issue", "next problem",
               "move on"]
        return any(k in text for k in kws)

    @staticmethod
    def _fuzzy_match(text: str, keyword: str, min_prefix: int = 4) -> bool:
        """Check if any word in text shares a prefix with keyword.

        Simple typo tolerance: if a word starts with the same first N chars
        (N = min_prefix or len(keyword) if shorter) as the keyword, it's a match.
        Catches "confrimed"→"confirmed", "reoslved"→"resolved", etc.
        """
        if len(keyword) < min_prefix:
            prefix = keyword
        else:
            prefix = keyword[:min_prefix]
        return any(w.startswith(prefix) for w in text.split())

    # ------------------------------------------------------------------
    # Response formatting
    # ------------------------------------------------------------------

    def _maybe_rephrase(self, response: str) -> str:
        """Rephrase via LLM if available, otherwise return unchanged."""
        if self._rephraser is not None:
            return self._rephraser.rephrase(response, self.state.phase)
        return response

    def _make_response(self, response: str, status: str = "in_progress") -> dict:
        """Wrap response in standard return dict."""
        response = self._maybe_rephrase(response)
        return {
            "agent_response": response,
            "current_phase": self.state.phase,
            "phase_name": self.state.phase_name,
            "status": status,
            "error_candidates": [
                {"error_id": c.error_id, "confidence": c.confidence}
                for c in self.state.error_candidates
            ] if self.state.error_candidates else [],
            "confirmed_error": self.state.confirmed_error_id,
            "confirmed_root_cause": self.state.confirmed_root_cause,
            "evidence_collected": dict(self.state.evidence_collected),
            "turn_count": self.state.turn_count,
        }

    def get_conversation_summary(self) -> dict:
        """Return full conversation summary for testing/debugging."""
        return {
            **self.state.summary(),
            "transcript": self.state.transcript,
        }
