"""
Tests for agent_tools.py — deterministic tests, no LLM needed.

Tests tools as plain functions via .invoke().
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agent_tools import rank_errors, get_evidence_checklist, determine_root_cause


# ============================================================
# TestRankErrorsTool
# ============================================================

class TestRankErrorsTool:
    """Tests for the rank_errors tool."""

    def test_output_format_has_three_candidates(self):
        result = rank_errors.invoke({"operator_description": "machine stopped"})
        # Should have 3 numbered candidates
        assert "1." in result
        assert "2." in result
        assert "3." in result

    def test_output_contains_confidence(self):
        result = rank_errors.invoke({"operator_description": "no pallet present"})
        assert "Confidence:" in result

    def test_no_pallet_is_top_result(self):
        result = rank_errors.invoke({"operator_description": "no pallet present check BG7"})
        lines = result.split("\n")
        assert "CP-AM-MAG-001" in lines[0]

    def test_front_cover_is_top_result(self):
        result = rank_errors.invoke({"operator_description": "front cover already present check BG8"})
        lines = result.split("\n")
        assert "CP-AM-MAG-002" in lines[0]

    def test_magazine_empty_is_top_result(self):
        result = rank_errors.invoke({"operator_description": "magazine is empty check BG5"})
        lines = result.split("\n")
        assert "CP-AM-MAG-003" in lines[0]

    def test_vague_input_returns_results(self):
        result = rank_errors.invoke({"operator_description": "something is wrong"})
        assert "CP-AM-MAG" in result

    def test_empty_input_returns_results(self):
        result = rank_errors.invoke({"operator_description": ""})
        assert "CP-AM-MAG" in result
        assert "Confidence:" in result


# ============================================================
# TestGetEvidenceChecklistTool
# ============================================================

class TestGetEvidenceChecklistTool:
    """Tests for the get_evidence_checklist tool."""

    def test_valid_error_001_returns_bg7(self):
        result = get_evidence_checklist.invoke({"error_id": "CP-AM-MAG-001"})
        assert "BG7" in result
        assert "EV-001" in result

    def test_valid_error_002_returns_bg8(self):
        result = get_evidence_checklist.invoke({"error_id": "CP-AM-MAG-002"})
        assert "BG8" in result
        assert "EV-002" in result

    def test_valid_error_003_returns_bg5(self):
        result = get_evidence_checklist.invoke({"error_id": "CP-AM-MAG-003"})
        assert "BG5" in result
        assert "EV-003" in result

    def test_invalid_error_id(self):
        result = get_evidence_checklist.invoke({"error_id": "INVALID"})
        assert "Unknown error ID" in result

    def test_contains_questions(self):
        result = get_evidence_checklist.invoke({"error_id": "CP-AM-MAG-001"})
        assert "Question:" in result

    def test_contains_evidence_names(self):
        result = get_evidence_checklist.invoke({"error_id": "CP-AM-MAG-001"})
        assert "HMI Error Message" in result
        assert "Sensor Status" in result


# ============================================================
# TestDetermineRootCauseTool
# ============================================================

class TestDetermineRootCauseTool:
    """Tests for the determine_root_cause tool."""

    # --- CP-AM-MAG-001 (No pallet) ---

    def test_001_absent_off_returns_bg7_01(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-001",
            "physical_state": "absent",
            "sensor_state": "off",
        })
        assert "BG7-01" in result
        assert "Resolution steps:" in result

    def test_001_present_off_returns_bg7_02(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-001",
            "physical_state": "present",
            "sensor_state": "off",
        })
        assert "BG7-02" in result

    # --- CP-AM-MAG-002 (Front cover) ---

    def test_002_present_on_returns_bg8_01(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-002",
            "physical_state": "present",
            "sensor_state": "on",
        })
        assert "BG8-01" in result

    def test_002_absent_on_returns_bg8_02(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-002",
            "physical_state": "absent",
            "sensor_state": "on",
        })
        assert "BG8-02" in result

    # --- CP-AM-MAG-003 (Magazine empty) ---

    def test_003_absent_off_returns_bg5_01(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-003",
            "physical_state": "absent",
            "sensor_state": "off",
        })
        assert "BG5-01" in result

    def test_003_present_off_returns_bg5_02(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-003",
            "physical_state": "present",
            "sensor_state": "off",
        })
        assert "BG5-02" in result

    # --- Edge cases ---

    def test_invalid_error_id(self):
        result = determine_root_cause.invoke({
            "error_id": "INVALID",
            "physical_state": "absent",
            "sensor_state": "off",
        })
        assert "Unknown error ID" in result

    def test_partial_state_treated_like_present(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-001",
            "physical_state": "partial",
            "sensor_state": "off",
        })
        assert "BG7-02" in result  # partial + off → sensor fault

    def test_resolution_steps_included(self):
        result = determine_root_cause.invoke({
            "error_id": "CP-AM-MAG-001",
            "physical_state": "absent",
            "sensor_state": "off",
        })
        assert "1." in result
        assert "pallet" in result.lower()
