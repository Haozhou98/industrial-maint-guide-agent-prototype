"""
Test suite for ErrorRanker (Goal 4).

Test groups:
  1. Clear, direct descriptions (high confidence)
  2. Vague/ambiguous descriptions (lower confidence, ranker still helps)
  3. Partial information (sensor tags, keywords only)
  4. Edge cases (no error, gibberish, multi-error mentions)
  5. Structural tests (return format, top_k, score range)
"""

import sys
from pathlib import Path

import pytest

# Add src to path so we can import error_ranker
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from error_ranker import ErrorRanker, RankingResult

# Path to Goal 1 data
DATA_PATH = str(Path(__file__).parent.parent / "data" / "p6_errors_structured.jsonl")


@pytest.fixture
def ranker():
    """Create an ErrorRanker loaded with Goal 1 data."""
    return ErrorRanker(DATA_PATH)


# ============================================================
# Group 1: Clear, Direct Descriptions (high confidence expected)
# ============================================================

class TestClearDescriptions:
    """Operator provides exact or near-exact error messages."""

    def test_verbatim_no_pallet(self, ranker):
        """Operator reads exact HMI message for CP-AM-MAG-001."""
        result = ranker.rank_errors(
            "The conveyor is stopped. The HMI says 'No pallet present! Check pallet/sensor BG7.'"
        )
        assert result[0].error_id == "CP-AM-MAG-001"
        assert result[0].confidence >= 0.90

    def test_verbatim_front_cover(self, ranker):
        """Operator reads exact HMI message for CP-AM-MAG-002."""
        result = ranker.rank_errors(
            "Error on the HMI: 'Front cover already present! Check workpiece/sensor BG8.'"
        )
        assert result[0].error_id == "CP-AM-MAG-002"
        assert result[0].confidence >= 0.90

    def test_verbatim_magazine_empty(self, ranker):
        """Operator reads exact HMI message for CP-AM-MAG-003."""
        result = ranker.rank_errors(
            "Magazine is empty! Please refill or check sensor BG5."
        )
        assert result[0].error_id == "CP-AM-MAG-003"
        assert result[0].confidence >= 0.90

    def test_clear_no_pallet_natural(self, ranker):
        """Operator uses natural language describing missing pallet.
        No HMI text or sensor tag, so confidence is moderate — dialogue
        would follow up by asking for the error message."""
        result = ranker.rank_errors(
            "The pallet is missing from the carrier. The CP-AM-MAG stopped."
        )
        assert result[0].error_id == "CP-AM-MAG-001"
        assert result[0].confidence >= 0.35

    def test_clear_front_cover_natural(self, ranker):
        """Operator describes part already on pallet."""
        result = ranker.rank_errors(
            "There's already a front cover on the pallet and the magazine won't release a new one."
        )
        assert result[0].error_id == "CP-AM-MAG-002"
        assert result[0].confidence >= 0.25

    def test_clear_magazine_empty_natural(self, ranker):
        """Operator describes empty magazine with 'magazine is empty' phrase."""
        result = ranker.rank_errors(
            "Magazine is empty error. We need to refill the supply."
        )
        assert result[0].error_id == "CP-AM-MAG-003"
        assert result[0].confidence >= 0.75


# ============================================================
# Group 2: Vague / Ambiguous Descriptions
# ============================================================

class TestVagueDescriptions:
    """Operator provides incomplete or unclear descriptions."""

    def test_vague_line_stopped(self, ranker):
        """Very vague: only says line stopped. All errors could match."""
        result = ranker.rank_errors(
            "Something's wrong with the magazine line. It won't move."
        )
        # Should still return results (low confidence is fine)
        assert len(result) > 0
        # All should be low confidence since no specific error info
        assert result[0].confidence <= 0.60

    def test_vague_red_error(self, ranker):
        """Operator sees error but can't read it."""
        result = ranker.rank_errors(
            "There's a red error on the screen but I can't read it."
        )
        assert len(result) > 0
        # Very low specificity — confidence should be modest
        assert result[0].confidence <= 0.50

    def test_vague_something_broken(self, ranker):
        """Extremely vague description."""
        result = ranker.rank_errors(
            "Something broke on the machine."
        )
        assert len(result) > 0
        assert result[0].confidence <= 0.30


# ============================================================
# Group 3: Partial Information (sensor tags, keywords)
# ============================================================

class TestPartialInformation:
    """Operator provides some specific details but not the full picture."""

    def test_sensor_bg7_only(self, ranker):
        """Operator mentions BG7 sensor — should point to CP-AM-MAG-001."""
        result = ranker.rank_errors(
            "BG7 LED is off and the line is blocked."
        )
        assert result[0].error_id == "CP-AM-MAG-001"
        assert result[0].confidence >= 0.15

    def test_sensor_bg8_only(self, ranker):
        """Operator mentions BG8 sensor — should point to CP-AM-MAG-002."""
        result = ranker.rank_errors(
            "The BG8 sensor light is on but there shouldn't be a part."
        )
        assert result[0].error_id == "CP-AM-MAG-002"
        assert result[0].confidence >= 0.15

    def test_sensor_bg5_only(self, ranker):
        """Operator mentions BG5 sensor — should point to CP-AM-MAG-003."""
        result = ranker.rank_errors(
            "BG5 is not lighting up even after I loaded parts."
        )
        assert result[0].error_id == "CP-AM-MAG-003"
        assert result[0].confidence >= 0.15

    def test_keyword_pallet_only(self, ranker):
        """Mentions pallet without full error message."""
        result = ranker.rank_errors(
            "Something about parts already being on the pallet."
        )
        assert result[0].error_id == "CP-AM-MAG-002"
        assert result[0].confidence >= 0.15

    def test_keyword_refill(self, ranker):
        """Mentions refill — should match magazine empty."""
        result = ranker.rank_errors(
            "I think I need to refill something. The machine stopped."
        )
        assert result[0].error_id == "CP-AM-MAG-003"
        assert result[0].confidence >= 0.15


# ============================================================
# Group 4: Edge Cases
# ============================================================

class TestEdgeCases:
    """Unusual inputs that shouldn't crash the ranker."""

    def test_no_error_condition(self, ranker):
        """Input describes normal operation — all confidences should be very low."""
        result = ranker.rank_errors(
            "Everything is fine. Machine is working normally."
        )
        assert len(result) > 0
        assert result[0].confidence <= 0.30

    def test_empty_string(self, ranker):
        """Empty input should return results with 0 confidence."""
        result = ranker.rank_errors("")
        assert len(result) > 0
        assert result[0].confidence == 0.0

    def test_gibberish(self, ranker):
        """Random text should return low confidence."""
        result = ranker.rank_errors(
            "asdf qwerty zxcv hello world foo bar baz"
        )
        assert len(result) > 0
        assert result[0].confidence <= 0.10

    def test_multi_system_mention(self, ranker):
        """Mentions multiple systems — should still rank CP-AM-MAG correctly."""
        result = ranker.rank_errors(
            "CP-AM-MAG, CP-F-LINEAR, and everything has a pallet problem."
        )
        assert result[0].error_id == "CP-AM-MAG-001"
        assert result[0].confidence >= 0.30

    def test_long_rambling_input(self, ranker):
        """Long input with buried keyword — should still find it."""
        result = ranker.rank_errors(
            "So I was walking past the production line and noticed that the "
            "conveyor had stopped and someone told me earlier today that there "
            "might be a problem with parts and I looked at the screen and it "
            "said something about no pallet present on the CP-AM-MAG."
        )
        assert result[0].error_id == "CP-AM-MAG-001"
        assert result[0].confidence >= 0.50


# ============================================================
# Group 5: Structural / API Tests
# ============================================================

class TestStructural:
    """Verify return types, score ranges, and top_k behavior."""

    def test_returns_ranking_results(self, ranker):
        """rank_errors returns list of RankingResult objects."""
        results = ranker.rank_errors("No pallet present")
        assert isinstance(results, list)
        assert all(isinstance(r, RankingResult) for r in results)

    def test_top_k_parameter(self, ranker):
        """top_k limits number of results."""
        results_1 = ranker.rank_errors("error on the machine", top_k=1)
        results_2 = ranker.rank_errors("error on the machine", top_k=2)
        results_3 = ranker.rank_errors("error on the machine", top_k=3)
        assert len(results_1) == 1
        assert len(results_2) == 2
        assert len(results_3) == 3

    def test_confidence_range(self, ranker):
        """All confidence scores should be in [0, 1]."""
        results = ranker.rank_errors(
            "No pallet present! Check pallet/sensor BG7. The conveyor stopped."
        )
        for r in results:
            assert 0.0 <= r.confidence <= 1.0

    def test_results_sorted_descending(self, ranker):
        """Results should be sorted by confidence, highest first."""
        results = ranker.rank_errors("Something went wrong at the magazine station.")
        for i in range(len(results) - 1):
            assert results[i].confidence >= results[i + 1].confidence

    def test_matched_keywords_populated(self, ranker):
        """When there's a match, matched_keywords should not be empty."""
        results = ranker.rank_errors("No pallet present on the carrier")
        top = results[0]
        assert len(top.matched_keywords) > 0

    def test_reasoning_populated(self, ranker):
        """When there's a match, reasoning should explain why."""
        results = ranker.rank_errors("No pallet present on the carrier")
        top = results[0]
        assert len(top.reasoning) > 0
        assert top.reasoning != "No matching keywords found"

    def test_no_match_reasoning(self, ranker):
        """When nothing matches, reasoning should say so."""
        results = ranker.rank_errors("asdf qwerty")
        # At least one result should have the no-match reasoning
        no_match_results = [r for r in results if r.reasoning == "No matching keywords found"]
        assert len(no_match_results) > 0

    def test_error_data_loaded(self, ranker):
        """Ranker should have loaded all 3 errors."""
        assert len(ranker.errors) == 3
        ids = {e["error_id"] for e in ranker.errors}
        assert ids == {"CP-AM-MAG-001", "CP-AM-MAG-002", "CP-AM-MAG-003"}

    def test_symptom_index_built(self, ranker):
        """Symptom index should have entries for all 3 errors."""
        assert len(ranker.symptom_index) == 3
        for eid in ["CP-AM-MAG-001", "CP-AM-MAG-002", "CP-AM-MAG-003"]:
            assert eid in ranker.symptom_index
            idx = ranker.symptom_index[eid]
            assert len(idx["primary_keywords"]) > 0
            assert len(idx["sensor_keywords"]) > 0
