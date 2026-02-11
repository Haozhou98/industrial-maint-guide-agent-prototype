"""
Tests for LLMRephraser — all pass WITHOUT Ollama running.

Tests:
  - Disabled mode returns templates as-is
  - Unavailable Ollama falls back gracefully
  - Think-tag stripping (single-line, multi-line, no tags)
  - Agent with None and disabled rephraser behaves identically
"""

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock
import urllib.error

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from llm_rephraser import LLMRephraser
from diagnostic_agent import DiagnosticAgent

DATA_DIR = Path(__file__).parent.parent / "data"
ERROR_JSONL = str(DATA_DIR / "p6_errors_structured.jsonl")
EVIDENCE_JSON = str(DATA_DIR / "p6_evidence_requirements.json")


# ============================================================
# Disabled mode
# ============================================================

class TestDisabledMode:
    """When enabled=False, rephraser should be a transparent pass-through."""

    def test_disabled_is_not_available(self):
        r = LLMRephraser(enabled=False)
        assert r.is_available() is False

    def test_disabled_returns_template(self):
        r = LLMRephraser(enabled=False)
        template = "Check the BG7 sensor LED on the I/O module."
        assert r.rephrase(template, phase=3) == template

    def test_disabled_no_network_call(self):
        """Disabled rephraser should never touch the network."""
        with patch("llm_rephraser.urllib.request.urlopen") as mock_urlopen:
            r = LLMRephraser(enabled=False)
            r.is_available()
            r.rephrase("test", phase=1)
            mock_urlopen.assert_not_called()

    def test_disabled_last_was_rephrased_false(self):
        r = LLMRephraser(enabled=False)
        r.rephrase("test", phase=1)
        assert r.last_was_rephrased is False


# ============================================================
# Unavailable Ollama
# ============================================================

class TestUnavailableOllama:
    """When Ollama is not running, everything should fall back gracefully."""

    def test_connection_refused_returns_false(self):
        with patch("llm_rephraser.urllib.request.urlopen",
                    side_effect=urllib.error.URLError("Connection refused")):
            r = LLMRephraser()
            assert r.is_available() is False

    def test_timeout_returns_false(self):
        with patch("llm_rephraser.urllib.request.urlopen",
                    side_effect=TimeoutError):
            r = LLMRephraser()
            assert r.is_available() is False

    def test_rephrase_fallback_on_unavailable(self):
        r = LLMRephraser()
        r._available = False
        template = "Is there a pallet on the carrier?"
        assert r.rephrase(template, phase=3) == template

    def test_rephrase_fallback_on_generate_error(self):
        """If liveness passes but generate fails, returns template."""
        r = LLMRephraser()
        r._available = True  # pretend liveness passed
        with patch("llm_rephraser.urllib.request.urlopen",
                    side_effect=urllib.error.URLError("Connection refused")):
            template = "Check the sensor."
            result = r.rephrase(template, phase=2)
            assert result == template
            assert r._consecutive_failures == 1
            assert r._available is True  # still available after 1 failure

    def test_disables_after_two_consecutive_failures(self):
        """After 2 consecutive generate failures, disables for session."""
        r = LLMRephraser()
        r._available = True
        with patch("llm_rephraser.urllib.request.urlopen",
                    side_effect=urllib.error.URLError("Connection refused")):
            r.rephrase("test", phase=1)
            r.rephrase("test", phase=1)
            assert r._available is False
            assert r._consecutive_failures == 2

    def test_availability_cached(self):
        """Once probed, result is cached — no repeated network calls."""
        r = LLMRephraser()
        r._available = False
        with patch("llm_rephraser.urllib.request.urlopen") as mock:
            assert r.is_available() is False
            mock.assert_not_called()


# ============================================================
# Think-tag stripping
# ============================================================

class TestThinkTagStripping:
    """DeepSeek-R1 wraps reasoning in <think>...</think> tags."""

    def test_single_line_think(self):
        text = "<think>reasoning here</think>The actual response."
        assert LLMRephraser._strip_think_tags(text) == "The actual response."

    def test_multiline_think(self):
        text = (
            "<think>\nI need to rephrase this.\n"
            "Let me think about the right tone.\n</think>\n"
            "Here's what to check on the equipment."
        )
        assert LLMRephraser._strip_think_tags(text) == "Here's what to check on the equipment."

    def test_no_think_tags(self):
        text = "A normal response without any think tags."
        assert LLMRephraser._strip_think_tags(text) == text

    def test_empty_think_tags(self):
        text = "<think></think>Just the response."
        assert LLMRephraser._strip_think_tags(text) == "Just the response."

    def test_multiple_think_blocks(self):
        text = "<think>first</think>Hello <think>second</think>world."
        assert LLMRephraser._strip_think_tags(text) == "Hello world."


# ============================================================
# Agent integration — None and disabled rephraser
# ============================================================

class TestAgentWithRephraser:
    """Agent should behave identically with None or disabled rephraser."""

    def test_agent_none_rephraser_greeting(self):
        agent = DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON)
        greeting = agent.start_conversation()
        assert "CP-F" in greeting or "troubleshoot" in greeting.lower()

    def test_agent_disabled_rephraser_greeting(self):
        r = LLMRephraser(enabled=False)
        agent = DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON, llm_rephraser=r)
        greeting = agent.start_conversation()
        assert "CP-F" in greeting or "troubleshoot" in greeting.lower()

    def test_agent_none_vs_disabled_identical(self):
        """Both should produce identical template responses."""
        agent_none = DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON)
        agent_disabled = DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON,
                                         llm_rephraser=LLMRephraser(enabled=False))

        g1 = agent_none.start_conversation()
        g2 = agent_disabled.start_conversation()
        assert g1 == g2

        r1 = agent_none.process_operator_input("no pallet present check bg7")
        r2 = agent_disabled.process_operator_input("no pallet present check bg7")
        assert r1["agent_response"] == r2["agent_response"]
        assert r1["current_phase"] == r2["current_phase"]

    def test_agent_with_unavailable_rephraser(self):
        """Agent with rephraser that can't reach Ollama still works."""
        r = LLMRephraser()
        r._available = False
        agent = DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON, llm_rephraser=r)
        greeting = agent.start_conversation()
        assert "CP-F" in greeting or "troubleshoot" in greeting.lower()
        result = agent.process_operator_input("no pallet present check bg7")
        assert result["current_phase"] == 3


# ============================================================
# Output guardrails — _sanitize()
# ============================================================

class TestOutputGuardrails:
    """Verify _sanitize() catches bad LLM output."""

    def test_meta_commentary_stripped(self):
        """Lines starting with meta-commentary patterns are removed."""
        template = "Check the BG7 sensor."
        rephrased = "Here's a rephrased version:\nPlease take a look at the BG7 sensor."
        result = LLMRephraser._sanitize(rephrased, template)
        assert result == "Please take a look at the BG7 sensor."

    def test_length_guard_rejects_verbose(self):
        """Output >2x template length is discarded."""
        template = "Check the sensor."
        verbose = "A" * (len(template) * 3)
        result = LLMRephraser._sanitize(verbose, template)
        assert result == template

    def test_hallucination_keywords_rejected(self):
        """Output containing hallucination keywords is discarded."""
        template = "Check the BG7 sensor LED."
        bad_output = "Here is a more concise version of the message."
        # "concise" and "version" are hallucination keywords
        result = LLMRephraser._sanitize(bad_output, template)
        assert result == template

    def test_clean_output_passes(self):
        """Normal rephrased text passes through unchanged."""
        template = "Check the BG7 sensor LED on the I/O module."
        clean = "Could you take a look at the BG7 sensor LED on the I/O module?"
        result = LLMRephraser._sanitize(clean, template)
        assert result == clean

    def test_separator_lines_stripped(self):
        """Lines that are just '---' are removed."""
        template = "Check the BG7 sensor LED on the I/O module."
        rephrased = "Could you check the BG7 sensor LED?\n---"
        result = LLMRephraser._sanitize(rephrased, template)
        assert "---" not in result
        assert "Could you check the BG7 sensor LED?" in result
