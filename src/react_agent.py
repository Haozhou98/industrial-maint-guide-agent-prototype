"""
P6 Diagnostic Agent — ReAct Agent (LLM as Backbone)

Uses LangChain + Ollama to create a ReAct agent that reasons about
CP-AM-MAG equipment errors. The LLM decides when to use tools
(rank_errors, get_evidence_checklist, determine_root_cause) and
how to respond naturally.

Falls back to legacy template-based DiagnosticAgent if Ollama is
unreachable.
"""

import sys
import urllib.request
import urllib.error
from pathlib import Path

from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_ollama import ChatOllama

sys.path.insert(0, str(Path(__file__).parent))

from agent_tools import ALL_TOOLS

SYSTEM_PROMPT = """\
You are a diagnostic assistant for the CP-AM-MAG module (Cyber-Physical Application Module — Magazine) on a CP-F production line.

You help operators troubleshoot exactly 3 known errors:
1. "No pallet present" (sensor BG7) — CP-AM-MAG-001
2. "Front cover already present" (sensor BG8) — CP-AM-MAG-002
3. "Magazine is empty" (sensor BG5) — CP-AM-MAG-003

WORKFLOW:
1. Greet the operator and ask what they're seeing.
2. When they describe symptoms or an error message, use the rank_errors tool to identify the most likely error.
3. Once you know the error, use get_evidence_checklist to see what physical and sensor checks are needed.
4. Ask the operator about the physical state (is the pallet/part/magazine present?) and sensor LED status (on/off?) — one question at a time or combined if natural.
5. Once you have both physical state and sensor state, use determine_root_cause to get the fix.
6. Deliver the resolution steps clearly to the operator.
7. Ask if the fix worked. If yes, close the conversation.

RULES:
- Keep responses brief and clear (2-3 sentences max).
- Ask one question at a time unless combining physical + sensor check naturally.
- Always use the tools — never guess error IDs, root causes, or resolution steps.
- Use correct technical terms: "pallet", "carrier", "BG7/BG8/BG5", "HMI", "I/O module".
- If the operator says "thank you", "thanks", "it's fixed", or similar → respond briefly and close.
- If the operator asks about a different issue, start fresh.
- Do not invent errors or symptoms that are not in the system.
- Do not provide lengthy checklists or numbered diagnostic procedures unless delivering resolution steps from the determine_root_cause tool."""

DATA_DIR = Path(__file__).parent.parent / "data"
_ERROR_JSONL = str(DATA_DIR / "p6_errors_structured.jsonl")
_EVIDENCE_JSON = str(DATA_DIR / "p6_evidence_requirements.json")

FAREWELL_INDICATORS = [
    "glad to help", "you're welcome", "take care", "goodbye",
    "let me know if", "anything else", "happy to help",
]


class ReactDiagnosticAgent:
    """ReAct diagnostic agent using LangChain + Ollama.

    Uses tool-calling to drive diagnostic workflow. Falls back to
    legacy template agent if Ollama is unreachable.
    """

    def __init__(self, model: str = "qwen2.5:7b",
                 base_url: str = "http://localhost:11434",
                 max_history_turns: int = 20,
                 verbose: bool = False):
        self.model = model
        self.base_url = base_url
        self.max_history_turns = max_history_turns
        self.verbose = verbose

        self._executor = None
        self._legacy_agent = None
        self._is_legacy = False
        self._chat_history = []

    def _check_ollama(self) -> bool:
        """Check if Ollama is reachable."""
        try:
            req = urllib.request.Request(
                f"{self.base_url}/api/tags",
                method="GET",
            )
            urllib.request.urlopen(req, timeout=3)
            return True
        except (urllib.error.URLError, OSError):
            return False

    def _init_executor(self):
        """Initialize LangChain agent executor (lazy, on first use)."""
        if self._executor is not None:
            return

        if not self._check_ollama():
            self._init_legacy()
            return

        llm = ChatOllama(
            model=self.model,
            base_url=self.base_url,
            temperature=0.1,
            num_predict=512,
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

        agent = create_tool_calling_agent(llm, ALL_TOOLS, prompt)
        self._executor = AgentExecutor(
            agent=agent,
            tools=ALL_TOOLS,
            verbose=self.verbose,
            handle_parsing_errors=True,
            max_iterations=10,
        )

    def _init_legacy(self):
        """Fall back to legacy template-based agent."""
        from diagnostic_agent import DiagnosticAgent
        self._legacy_agent = DiagnosticAgent(_ERROR_JSONL, _EVIDENCE_JSON)
        self._is_legacy = True

    @property
    def is_legacy(self) -> bool:
        return self._is_legacy

    def start_conversation(self) -> dict:
        """Start a new conversation, resetting history."""
        self._init_executor()
        self._chat_history = []

        if self._is_legacy:
            greeting = self._legacy_agent.start_conversation()
            return {
                "agent_response": greeting,
                "status": "in_progress",
                "mode": "legacy",
            }

        # Use the agent for the greeting
        result = self._executor.invoke({
            "input": "Hello, I need help with an equipment issue.",
            "chat_history": [],
        })
        response = result["output"]
        self._chat_history.append(HumanMessage(content="Hello, I need help with an equipment issue."))
        self._chat_history.append(AIMessage(content=response))

        return {
            "agent_response": response,
            "status": "in_progress",
            "mode": "react",
        }

    def process_input(self, operator_text: str) -> dict:
        """Process operator input and return response."""
        if self._is_legacy:
            result = self._legacy_agent.process_operator_input(operator_text)
            return {
                "agent_response": result["agent_response"],
                "status": result["status"],
                "mode": "legacy",
            }

        if self._executor is None:
            self._init_executor()
            if self._is_legacy:
                return self.process_input(operator_text)

        result = self._executor.invoke({
            "input": operator_text,
            "chat_history": list(self._chat_history),
        })
        response = result["output"]

        # Update history
        self._chat_history.append(HumanMessage(content=operator_text))
        self._chat_history.append(AIMessage(content=response))
        self._trim_history()

        # Detect farewell / completion
        status = "in_progress"
        response_lower = response.lower()
        if any(indicator in response_lower for indicator in FAREWELL_INDICATORS):
            status = "complete"

        return {
            "agent_response": response,
            "status": status,
            "mode": "react",
        }

    def _trim_history(self):
        """Trim chat history to max_history_turns exchanges (pairs of messages)."""
        max_messages = self.max_history_turns * 2
        if len(self._chat_history) > max_messages:
            self._chat_history = self._chat_history[-max_messages:]
