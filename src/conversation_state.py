"""
P6 Diagnostic Agent — Conversation State (Goal 6)

Tracks dialogue state across turns: current phase, evidence collected,
operator inputs, agent responses, and full transcript.
"""

from dataclasses import dataclass, field
from datetime import datetime


# Phase name lookup
PHASE_NAMES = {
    1: "Greeting & Context",
    2: "Observation Collection",
    3: "Evidence Gathering",
    4: "Hypothesis Confirmation",
    5: "Guided Resolution",
}


@dataclass
class ConversationState:
    """Tracks state throughout a diagnostic conversation."""

    phase: int = 1
    turn_count: int = 0

    # Error identification
    error_candidates: list = field(default_factory=list)
    confirmed_error_id: str = ""
    confirmed_root_cause: str = ""

    # Evidence
    evidence_collected: dict = field(default_factory=dict)

    # Conversation history
    operator_inputs: list = field(default_factory=list)
    agent_responses: list = field(default_factory=list)

    # Navigation
    phases_visited: list = field(default_factory=list)
    latest_input: str = ""

    # Metadata
    timestamp_start: str = field(default_factory=lambda: datetime.now().isoformat())

    def add_operator_input(self, text: str) -> None:
        """Record operator input and increment turn count."""
        self.operator_inputs.append(text)
        self.latest_input = text
        self.turn_count += 1

    def add_agent_response(self, text: str) -> None:
        """Record agent response."""
        self.agent_responses.append(text)

    def set_phase(self, phase: int) -> None:
        """Move to a phase, tracking history."""
        if phase not in self.phases_visited:
            self.phases_visited.append(phase)
        self.phase = phase

    def record_evidence(self, evidence_id: str, finding: str) -> None:
        """Record a piece of evidence."""
        self.evidence_collected[evidence_id] = finding

    @property
    def transcript(self) -> list:
        """Return full conversation transcript as list of (role, text) tuples."""
        turns = []
        for i in range(max(len(self.operator_inputs), len(self.agent_responses))):
            if i < len(self.operator_inputs):
                turns.append(("operator", self.operator_inputs[i]))
            if i < len(self.agent_responses):
                turns.append(("agent", self.agent_responses[i]))
        return turns

    @property
    def phase_name(self) -> str:
        """Current phase name."""
        return PHASE_NAMES.get(self.phase, "Unknown")

    def summary(self) -> dict:
        """Return conversation summary for testing/debugging."""
        return {
            "total_turns": self.turn_count,
            "current_phase": self.phase,
            "phase_name": self.phase_name,
            "error_identified": self.confirmed_error_id or (
                self.error_candidates[0].error_id if self.error_candidates else None
            ),
            "confirmed_root_cause": self.confirmed_root_cause,
            "evidence_collected": dict(self.evidence_collected),
            "phases_visited": list(self.phases_visited),
        }
