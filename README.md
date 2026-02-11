# P6 Diagnostic Agent

Interactive troubleshooting agent for the CP-AM-MAG (Cyber-Physical Application Module Magazine) on a CP-F production line. Guides operators through diagnosing and resolving 3 equipment errors via natural conversation.

## Errors Covered

| Error | Sensor | Root Causes |
|-------|--------|-------------|
| No pallet present | BG7 | Missing pallet, sensor malfunction |
| Front cover already present | BG8 | Workpiece on pallet, sensor false positive |
| Magazine is empty | BG5 | Depleted stock, sensor malfunction |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start Ollama and pull the model
ollama pull qwen2.5:7b

# Run the agent
python src/interactive.py
```

## Architecture

The agent has two modes:

**ReAct mode (default)** — LLM as reasoning backbone via LangChain + Ollama. The LLM decides when to call tools and how to respond naturally.

Three tools are available to the LLM:
- `rank_errors` — keyword-based error ranking from operator symptoms
- `get_evidence_checklist` — physical and sensor checks for a given error
- `determine_root_cause` — root cause determination from collected evidence

**Legacy mode** (`--legacy`) — deterministic 5-phase state machine with template responses. No LLM reasoning, just keyword matching and fixed dialogue flow.

If Ollama is unreachable, the agent falls back to legacy mode transparently.

## Usage

```bash
python src/interactive.py                    # ReAct agent (default)
python src/interactive.py --legacy           # Legacy template agent
python src/interactive.py --verbose          # Show tool calls
python src/interactive.py --model qwen2.5:3b # Different Ollama model
```

## Tests

```bash
pytest tests/ -v                    # Full suite (112 tests)
pytest tests/test_agent_tools.py    # Tool tests (22, no LLM needed)
pytest tests/test_react_agent.py    # Agent tests (12, mocked LLM)
pytest tests/test_ranking.py        # Error ranker (28)
pytest tests/test_e2e_scenarios.py  # Legacy agent e2e (26)
pytest tests/test_llm_rephraser.py  # LLM rephraser (24)
```

## Project Structure

```
p6-diagnostic-agent/
├── src/
│   ├── react_agent.py         # ReAct agent (LangChain + Ollama)
│   ├── agent_tools.py         # 3 LangChain tools
│   ├── diagnostic_agent.py    # Legacy template-based agent
│   ├── error_ranker.py        # Keyword-based error ranking
│   ├── conversation_state.py  # Dialogue state tracking
│   ├── llm_rephraser.py       # Cosmetic rephrasing (legacy mode)
│   └── interactive.py         # CLI entry point
├── data/
│   ├── p6_errors_structured.jsonl      # 3 error definitions (JSONL)
│   └── p6_evidence_requirements.json   # Evidence checklists per error
├── tests/                     # 112 tests
├── docs/                      # Dialogue design & evidence flows
│   ├── ollama_setup.md
│   ├── p6_dialogue_phases.md
│   ├── p6_dialogue_prompts.md
│   ├── p6_dialogue_branching_and_examples.md
│   └── p6_evidence_collection_flows.md
└── requirements.txt
```

## Ollama Setup

See [docs/ollama_setup.md](docs/ollama_setup.md) for installation and model recommendations.

Recommended model: `qwen2.5:7b` (good tool-calling + instruction-following).
