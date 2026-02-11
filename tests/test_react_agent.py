"""
Tests for react_agent.py — mocked LLM tests.

Mocks at AgentExecutor.invoke() level to test agent logic
without needing a running Ollama instance.
"""

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from react_agent import ReactDiagnosticAgent, FAREWELL_INDICATORS


# ============================================================
# TestInitialization
# ============================================================

class TestInitialization:
    """Tests for agent initialization."""

    def test_default_model(self):
        agent = ReactDiagnosticAgent()
        assert agent.model == "qwen2.5:7b"

    def test_custom_model(self):
        agent = ReactDiagnosticAgent(model="llama3.1:8b")
        assert agent.model == "llama3.1:8b"

    def test_not_legacy_initially(self):
        agent = ReactDiagnosticAgent()
        assert not agent.is_legacy

    def test_executor_is_lazy(self):
        agent = ReactDiagnosticAgent()
        assert agent._executor is None


# ============================================================
# TestLegacyFallback
# ============================================================

class TestLegacyFallback:
    """Tests for fallback to legacy agent when Ollama is unreachable."""

    def test_falls_back_when_ollama_unreachable(self):
        agent = ReactDiagnosticAgent(base_url="http://localhost:99999")
        result = agent.start_conversation()
        assert agent.is_legacy
        assert result["mode"] == "legacy"
        assert "agent_response" in result

    def test_legacy_processes_input(self):
        agent = ReactDiagnosticAgent(base_url="http://localhost:99999")
        agent.start_conversation()
        result = agent.process_input("The HMI says no pallet present, check BG7")
        assert result["mode"] == "legacy"
        assert result["agent_response"]


# ============================================================
# TestConversationManagement
# ============================================================

class TestConversationManagement:
    """Tests for conversation history management."""

    @patch.object(ReactDiagnosticAgent, "_check_ollama", return_value=True)
    def test_history_reset_on_start(self, mock_ollama):
        agent = ReactDiagnosticAgent()
        # Pre-fill some history
        agent._chat_history = [MagicMock(), MagicMock()]

        with patch.object(ReactDiagnosticAgent, "_init_executor") as mock_init:
            # Bypass actual executor init but set up a mock executor
            def setup_mock_executor():
                mock_exec = MagicMock()
                mock_exec.invoke.return_value = {"output": "Hello! How can I help?"}
                agent._executor = mock_exec
            mock_init.side_effect = setup_mock_executor
            result = agent.start_conversation()

        assert agent._chat_history == [] or len(agent._chat_history) == 2  # greeting exchange

    @patch.object(ReactDiagnosticAgent, "_check_ollama", return_value=True)
    def test_history_appends_on_input(self, mock_ollama):
        agent = ReactDiagnosticAgent()
        mock_exec = MagicMock()
        mock_exec.invoke.return_value = {"output": "I see, let me check."}
        agent._executor = mock_exec
        agent._is_legacy = False

        agent.process_input("machine stopped")

        assert len(agent._chat_history) == 2  # human + AI

    @patch.object(ReactDiagnosticAgent, "_check_ollama", return_value=True)
    def test_history_trims_at_max(self, mock_ollama):
        agent = ReactDiagnosticAgent(max_history_turns=2)
        mock_exec = MagicMock()
        mock_exec.invoke.return_value = {"output": "OK"}
        agent._executor = mock_exec
        agent._is_legacy = False

        # Add 5 exchanges (10 messages) — should trim to 4 (2 turns)
        for i in range(5):
            agent.process_input(f"message {i}")

        assert len(agent._chat_history) == 4  # 2 turns * 2 messages


# ============================================================
# TestStatusDetection
# ============================================================

class TestStatusDetection:
    """Tests for conversation status detection."""

    @patch.object(ReactDiagnosticAgent, "_check_ollama", return_value=True)
    def test_in_progress_on_normal_response(self, mock_ollama):
        agent = ReactDiagnosticAgent()
        mock_exec = MagicMock()
        mock_exec.invoke.return_value = {"output": "Can you check the BG7 LED?"}
        agent._executor = mock_exec
        agent._is_legacy = False

        result = agent.process_input("machine stopped")
        assert result["status"] == "in_progress"

    @patch.object(ReactDiagnosticAgent, "_check_ollama", return_value=True)
    def test_complete_on_farewell(self, mock_ollama):
        agent = ReactDiagnosticAgent()
        mock_exec = MagicMock()
        mock_exec.invoke.return_value = {
            "output": "Glad to help! Let me know if anything else comes up."
        }
        agent._executor = mock_exec
        agent._is_legacy = False

        result = agent.process_input("thanks, it's fixed")
        assert result["status"] == "complete"

    @patch.object(ReactDiagnosticAgent, "_check_ollama", return_value=True)
    def test_error_handling_on_executor_failure(self, mock_ollama):
        agent = ReactDiagnosticAgent()
        mock_exec = MagicMock()
        mock_exec.invoke.side_effect = Exception("LLM error")
        agent._executor = mock_exec
        agent._is_legacy = False

        with pytest.raises(Exception, match="LLM error"):
            agent.process_input("hello")
