"""
End-to-end test scenarios for DiagnosticAgent (Goal 6).

Simulates realistic operator interactions and verifies:
  - Correct error identification
  - Correct root cause determination
  - Appropriate phase transitions
  - Dialogue stays within turn budget (<= 5 turns)

Test groups:
  1. Clear cases (operator provides error message + evidence)
  2. Sensor fault cases (conflicting evidence)
  3. Vague cases (operator needs prompting)
  4. Agent lifecycle tests (init, state, summary)
"""

import sys
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from diagnostic_agent import DiagnosticAgent
from conversation_state import ConversationState

# Paths to data files
DATA_DIR = Path(__file__).parent.parent / "data"
ERROR_JSONL = str(DATA_DIR / "p6_errors_structured.jsonl")
EVIDENCE_JSON = str(DATA_DIR / "p6_evidence_requirements.json")


@pytest.fixture
def agent():
    """Create a fresh DiagnosticAgent for each test."""
    return DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON)


# ============================================================
# Group 1: Clear Cases — operator provides enough info
# ============================================================

class TestClearCases:
    """Operator provides error message and consistent evidence."""

    def test_no_pallet_missing(self, agent):
        """CP-AM-MAG-001: pallet missing, clear case."""
        agent.start_conversation()

        # Turn 1: Operator reports error with HMI message
        r1 = agent.process_operator_input(
            "The conveyor stopped. HMI says 'No pallet present! Check pallet/sensor BG7.'"
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-001"

        # Turn 2: Operator provides physical + sensor evidence
        r2 = agent.process_operator_input(
            "No pallet on the carrier, it's completely empty. BG7 is off."
        )
        assert r2["confirmed_root_cause"] == "BG7-01"
        assert r2["status"] == "resolution_delivered"
        assert "fix" in r2["agent_response"].lower() or "here's how" in r2["agent_response"].lower()

        # Turn 3: Operator confirms fix
        r3 = agent.process_operator_input(
            "Done. Loaded the pallet, pressed Repeat. Machine is running again."
        )
        assert r3["status"] == "complete"
        assert r3["turn_count"] <= 5

    def test_front_cover_present(self, agent):
        """CP-AM-MAG-002: workpiece on pallet, clear case."""
        agent.start_conversation()

        r1 = agent.process_operator_input(
            "Error on HMI: 'Front cover already present! Check workpiece/sensor BG8.'"
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-002"

        r2 = agent.process_operator_input(
            "Yes, there's a part on the pallet. BG8 is on."
        )
        assert r2["confirmed_root_cause"] == "BG8-01"
        assert r2["status"] == "resolution_delivered"

        r3 = agent.process_operator_input(
            "Removed the part, BG8 turned off. Pressed Repeat, it's working."
        )
        assert r3["status"] == "complete"
        assert r3["turn_count"] <= 5

    def test_magazine_empty(self, agent):
        """CP-AM-MAG-003: magazine depleted, clear case."""
        agent.start_conversation()

        r1 = agent.process_operator_input(
            "Magazine is empty! Please refill or check sensor BG5."
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-003"

        r2 = agent.process_operator_input(
            "Magazine is completely empty. BG5 is off."
        )
        assert r2["confirmed_root_cause"] == "BG5-01"
        assert r2["status"] == "resolution_delivered"

        r3 = agent.process_operator_input(
            "Refilled the magazine, BG5 is on now. Pressed Repeat, it's running."
        )
        assert r3["status"] == "complete"
        assert r3["turn_count"] <= 5


# ============================================================
# Group 2: Sensor Fault Cases — physical vs sensor conflict
# ============================================================

class TestSensorFaultCases:
    """Operator evidence points to sensor malfunction."""

    def test_no_pallet_sensor_fault(self, agent):
        """CP-AM-MAG-001: pallet present but BG7 off → sensor fault."""
        agent.start_conversation()

        r1 = agent.process_operator_input(
            "No pallet present error. HMI says check pallet sensor BG7."
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-001"

        r2 = agent.process_operator_input(
            "The pallet is definitely there, I loaded it. But BG7 is off."
        )
        assert r2["confirmed_root_cause"] == "BG7-02"
        assert r2["status"] == "resolution_delivered"
        assert "ignore" in r2["agent_response"].lower() or "report" in r2["agent_response"].lower()

        r3 = agent.process_operator_input(
            "Pressed Ignore, machine is running. I'll report BG7 to the lab manager."
        )
        assert r3["status"] == "complete"
        assert r3["turn_count"] <= 5

    def test_front_cover_sensor_false_positive(self, agent):
        """CP-AM-MAG-002: no part but BG8 on → sensor false positive."""
        agent.start_conversation()

        r1 = agent.process_operator_input(
            "Front cover already present error. Check workpiece sensor BG8."
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-002"

        r2 = agent.process_operator_input(
            "Nothing on the pallet, it's completely clear. BG8 is on though."
        )
        assert r2["confirmed_root_cause"] == "BG8-02"
        assert r2["status"] == "resolution_delivered"

        r3 = agent.process_operator_input(
            "Pressed Ignore. Machine is running again."
        )
        assert r3["status"] == "complete"
        assert r3["turn_count"] <= 5

    def test_magazine_sensor_fault(self, agent):
        """CP-AM-MAG-003: parts present but BG5 off → sensor fault."""
        agent.start_conversation()

        r1 = agent.process_operator_input(
            "Magazine is empty error but I just refilled it. Check sensor BG5."
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-003"

        r2 = agent.process_operator_input(
            "Parts are loaded in the magazine. BG5 is off."
        )
        assert r2["confirmed_root_cause"] == "BG5-02"
        assert r2["status"] == "resolution_delivered"

        r3 = agent.process_operator_input(
            "Pressed Ignore and reported to lab manager. Machine is running."
        )
        assert r3["status"] == "complete"
        assert r3["turn_count"] <= 5


# ============================================================
# Group 3: Vague Cases — need follow-up questions
# ============================================================

class TestVagueCases:
    """Operator provides incomplete info, agent must guide them."""

    def test_vague_then_clear(self, agent):
        """Operator is vague initially, then provides error message."""
        agent.start_conversation()

        # Turn 1: Very vague
        r1 = agent.process_operator_input(
            "Something is wrong with the machine. It stopped."
        )
        # Agent should ask for more info
        assert r1["current_phase"] <= 2
        assert "error message" in r1["agent_response"].lower() or "hmi" in r1["agent_response"].lower()

        # Turn 2: Operator provides error message
        r2 = agent.process_operator_input(
            "OK, it says 'No pallet present! Check pallet/sensor BG7.'"
        )
        assert r2["confirmed_error"] == "CP-AM-MAG-001"

        # Turn 3: Evidence
        r3 = agent.process_operator_input(
            "No pallet there. BG7 is off."
        )
        assert r3["confirmed_root_cause"] == "BG7-01"
        assert r3["status"] == "resolution_delivered"

        # Turn 4: Confirm
        r4 = agent.process_operator_input("Done. It's working now.")
        assert r4["status"] == "complete"
        assert r4["turn_count"] <= 5

    def test_partial_info_then_evidence(self, agent):
        """Operator gives partial info, agent identifies and gathers evidence."""
        agent.start_conversation()

        # Turn 1: Mentions magazine empty but no sensor
        r1 = agent.process_operator_input(
            "The magazine is empty on the CP-AM-MAG. Machine stopped."
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-003"

        # Turn 2: Evidence
        r2 = agent.process_operator_input(
            "Yeah completely empty. BG5 is off."
        )
        assert r2["confirmed_root_cause"] == "BG5-01"
        assert r2["status"] == "resolution_delivered"

        r3 = agent.process_operator_input("Refilled. Working again.")
        assert r3["status"] == "complete"
        assert r3["turn_count"] <= 5


# ============================================================
# Group 4: Bare Sensor Answers — operator doesn't repeat sensor name
# ============================================================

class TestBareSensorAnswers:
    """Operator answers 'on'/'off' without repeating the sensor name."""

    def test_bare_on_answer(self, agent):
        """Operator says just 'ON.' after being asked about BG8."""
        agent.start_conversation()
        r1 = agent.process_operator_input(
            "Front cover already present! Check workpiece/sensor BG8."
        )
        assert r1["confirmed_error"] == "CP-AM-MAG-002"

        # Physical + partial sensor: "Yes" → physical present, "is no" for BG8
        r2 = agent.process_operator_input(
            "Yes, there's a part on the pallet."
        )
        # Physical evidence collected, sensor still missing — asks about sensor
        assert r2["current_phase"] == 3

        # Bare answer: just "ON."
        r3 = agent.process_operator_input("ON.")
        assert "EV-002-03" in r3["evidence_collected"]
        assert r3["evidence_collected"]["EV-002-03"] == "on"
        assert r3["status"] == "resolution_delivered"

    def test_bare_off_answer(self, agent):
        """Operator says just 'off' after being asked about BG7."""
        agent.start_conversation()
        r1 = agent.process_operator_input(
            "No pallet present! Check pallet/sensor BG7."
        )
        r2 = agent.process_operator_input("No pallet there.")
        assert r2["current_phase"] == 3

        r3 = agent.process_operator_input("off")
        assert r3["evidence_collected"]["EV-001-03"] == "off"
        assert r3["status"] == "resolution_delivered"
        assert r3["confirmed_root_cause"] == "BG7-01"

    def test_its_on_answer(self, agent):
        """Operator says 'It's on.' for BG8."""
        agent.start_conversation()
        agent.process_operator_input(
            "Front cover already present! Check workpiece/sensor BG8."
        )
        agent.process_operator_input("Nothing on the pallet, it's completely clear.")
        r3 = agent.process_operator_input("It's on.")
        assert r3["evidence_collected"]["EV-002-03"] == "on"
        assert r3["confirmed_root_cause"] == "BG8-02"

    def test_sensor_is_no_means_off(self, agent):
        """Operator says 'BG8 is no' meaning the LED is not on."""
        agent.start_conversation()
        agent.process_operator_input(
            "Front cover already present! Check workpiece/sensor BG8."
        )
        r2 = agent.process_operator_input(
            "Yes. And the BG8 is no."
        )
        # "bg8 is no" should be interpreted as sensor off
        assert "EV-002-03" in r2["evidence_collected"]
        assert r2["evidence_collected"]["EV-002-03"] == "off"

    def test_it_is_on_answer(self, agent):
        """Operator says 'It is ON.' for BG5."""
        agent.start_conversation()
        agent.process_operator_input(
            "Magazine is empty! Please refill or check sensor BG5."
        )
        agent.process_operator_input("Parts are loaded in the magazine.")
        r3 = agent.process_operator_input("It is ON.")
        assert r3["evidence_collected"]["EV-003-03"] == "on"


# ============================================================
# Group 5: Agent Lifecycle Tests
# ============================================================

class TestAgentLifecycle:
    """Verify agent initialization, state tracking, and summary."""

    def test_agent_loads_data(self, agent):
        """Agent loads all knowledge bases without errors."""
        assert len(agent.errors) == 3
        assert len(agent.evidence_reqs) == 3
        assert agent.ranker is not None

    def test_start_conversation_returns_greeting(self, agent):
        """start_conversation returns a greeting string."""
        greeting = agent.start_conversation()
        assert isinstance(greeting, str)
        assert len(greeting) > 0

    def test_state_tracks_phases(self, agent):
        """Conversation state tracks phase transitions."""
        agent.start_conversation()
        agent.process_operator_input(
            "HMI says 'No pallet present! Check pallet/sensor BG7.'"
        )
        assert 1 in agent.state.phases_visited

    def test_state_tracks_evidence(self, agent):
        """Evidence is recorded in conversation state."""
        agent.start_conversation()
        agent.process_operator_input(
            "No pallet present! Check pallet/sensor BG7."
        )
        agent.process_operator_input(
            "No pallet. BG7 is off."
        )
        assert len(agent.state.evidence_collected) >= 2

    def test_conversation_summary(self, agent):
        """get_conversation_summary returns expected structure."""
        agent.start_conversation()
        agent.process_operator_input(
            "No pallet present! Check pallet/sensor BG7."
        )
        agent.process_operator_input(
            "No pallet there. BG7 is off."
        )

        summary = agent.get_conversation_summary()
        assert "total_turns" in summary
        assert "error_identified" in summary
        assert "confirmed_root_cause" in summary
        assert "evidence_collected" in summary
        assert "transcript" in summary

    def test_turn_count_accurate(self, agent):
        """Turn count matches number of operator inputs."""
        agent.start_conversation()
        agent.process_operator_input("Input 1")
        agent.process_operator_input("Input 2")
        agent.process_operator_input("Input 3")
        assert agent.state.turn_count == 3

    def test_fresh_state_per_conversation(self, agent):
        """Starting a new conversation resets state."""
        agent.start_conversation()
        agent.process_operator_input("No pallet present! Check pallet/sensor BG7.")
        assert agent.state.turn_count == 1

        # Start fresh
        agent.start_conversation()
        assert agent.state.turn_count == 0
        assert agent.state.confirmed_error_id == ""
        assert len(agent.state.evidence_collected) == 0


# ============================================================
# Group 6: Phase 5 Flexibility — various ways to close
# ============================================================

def _get_agent_to_phase5():
    """Helper: drive agent to phase 5 (resolution delivered) via BG7 clear case."""
    agent = DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON)
    agent.start_conversation()
    agent.process_operator_input(
        "No pallet present! Check pallet/sensor BG7."
    )
    r = agent.process_operator_input(
        "No pallet on the carrier. BG7 is off."
    )
    assert r["status"] == "resolution_delivered"
    assert r["current_phase"] == 5
    return agent


class TestPhase5Flexibility:
    """Phase 5 should accept varied confirmation/success phrasing."""

    def test_resolved_triggers_complete(self):
        """'Error resolved' should trigger completion."""
        agent = _get_agent_to_phase5()
        r = agent.process_operator_input("Error resolved.")
        assert r["status"] == "complete"

    def test_thank_you_triggers_complete(self):
        """'Thank you' should be treated as implicit success in phase 5."""
        agent = _get_agent_to_phase5()
        r = agent.process_operator_input("Thank you, that helped.")
        assert r["status"] == "complete"

    def test_typo_confirmed_triggers_complete(self):
        """Typo 'confrimed' should still match via fuzzy matching."""
        agent = _get_agent_to_phase5()
        r = agent.process_operator_input("confrimed it's fixed")
        assert r["status"] == "complete"

    def test_new_session_request(self):
        """'Can we start a new one?' should offer session reset."""
        agent = _get_agent_to_phase5()
        r = agent.process_operator_input("Can we move on to another issue?")
        assert r["status"] == "new_session_offered"
        assert "new" in r["agent_response"].lower()

    def test_all_good_triggers_complete(self):
        """'All good, thanks' should trigger completion."""
        agent = _get_agent_to_phase5()
        r = agent.process_operator_input("All good, thanks.")
        assert r["status"] == "complete"

    def test_move_on_request(self):
        """'Let's move on to another issue' should be detected."""
        agent = _get_agent_to_phase5()
        r = agent.process_operator_input("Let's move on to another issue.")
        assert r["status"] == "new_session_offered"
