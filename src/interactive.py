"""
P6 Diagnostic Agent — Interactive Terminal Session

Default: ReAct agent (LLM as backbone via Ollama)
Fallback: Legacy template agent (if Ollama unreachable or --legacy flag)

Run:
    python src/interactive.py                  # ReAct agent (default)
    python src/interactive.py --legacy         # Legacy template agent
    python src/interactive.py --verbose        # Show tool calls
    python src/interactive.py --model qwen2.5:3b  # Different model
    python src/interactive.py --no-llm         # Same as --legacy
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

DATA_DIR = Path(__file__).parent.parent / "data"
ERROR_JSONL = str(DATA_DIR / "p6_errors_structured.jsonl")
EVIDENCE_JSON = str(DATA_DIR / "p6_evidence_requirements.json")

CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
DIM = "\033[2m"
RESET = "\033[0m"


def _run_legacy():
    """Run the legacy template-based agent with optional LLM rephrasing."""
    from diagnostic_agent import DiagnosticAgent
    from llm_rephraser import LLMRephraser

    rephraser = LLMRephraser()
    if rephraser.is_available():
        llm_status = f"{GREEN}LLM rephrasing: ON (deepseek-r1:1.5b via Ollama){RESET}"
    else:
        llm_status = f"{YELLOW}LLM rephrasing: OFF (Ollama not running){RESET}"
        rephraser = None

    agent = DiagnosticAgent(ERROR_JSONL, EVIDENCE_JSON, llm_rephraser=rephraser)

    print(f"\n{DIM}{'─' * 60}")
    print("  P6 Diagnostic Agent — Legacy Mode")
    print(f"  Type 'quit' to exit, 'new' to start over")
    print(f"{'─' * 60}{RESET}")
    print(f"  {llm_status}\n")

    greeting = agent.start_conversation()
    llm_tag = f" {DIM}[LLM]{RESET}" if rephraser and rephraser.last_was_rephrased else ""
    print(f"{GREEN}Agent:{RESET} {greeting}{llm_tag}\n")

    while True:
        try:
            user_input = input(f"{CYAN}You:{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("\nGoodbye!")
            break
        if user_input.lower() == "new":
            greeting = agent.start_conversation()
            print(f"\n{DIM}--- New conversation ---{RESET}\n")
            print(f"{GREEN}Agent:{RESET} {greeting}\n")
            continue

        result = agent.process_operator_input(user_input)

        llm_tag = ""
        if rephraser and rephraser.last_was_rephrased:
            llm_tag = f" {DIM}[LLM]{RESET}"
        print(f"\n{GREEN}Agent:{RESET} {result['agent_response']}{llm_tag}\n")
        print(f"{DIM}  phase: {result['current_phase']} ({result['phase_name']}) | "
              f"turn: {result['turn_count']} | status: {result['status']}{RESET}")
        if result["confirmed_error"]:
            print(f"{DIM}  error: {result['confirmed_error']}{RESET}")
        if result["confirmed_root_cause"]:
            print(f"{DIM}  root cause: {result['confirmed_root_cause']}{RESET}")
        if result["evidence_collected"]:
            print(f"{DIM}  evidence: {result['evidence_collected']}{RESET}")
        print()

        if result["status"] == "complete":
            summary = agent.get_conversation_summary()
            print(f"{DIM}{'─' * 60}")
            print(f"  Session complete in {summary['total_turns']} turns")
            print(f"  Error: {summary['error_identified']}")
            print(f"  Root cause: {summary['confirmed_root_cause']}")
            print(f"{'─' * 60}{RESET}\n")


def _run_react(model: str, verbose: bool):
    """Run the ReAct agent (LLM as backbone)."""
    from react_agent import ReactDiagnosticAgent

    agent = ReactDiagnosticAgent(model=model, verbose=verbose)

    print(f"\n{DIM}{'─' * 60}")
    print("  P6 Diagnostic Agent — ReAct Mode")
    print(f"  Model: {model} via Ollama")
    print(f"  Type 'quit' to exit, 'new' to start over")
    print(f"{'─' * 60}{RESET}")

    result = agent.start_conversation()

    if agent.is_legacy:
        print(f"  {YELLOW}Ollama unreachable — fell back to legacy mode{RESET}\n")
    else:
        print(f"  {GREEN}ReAct agent ready{RESET}\n")

    print(f"{GREEN}Agent:{RESET} {result['agent_response']}\n")

    while True:
        try:
            user_input = input(f"{CYAN}You:{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("\nGoodbye!")
            break
        if user_input.lower() == "new":
            result = agent.start_conversation()
            print(f"\n{DIM}--- New conversation ---{RESET}\n")
            print(f"{GREEN}Agent:{RESET} {result['agent_response']}\n")
            continue

        result = agent.process_input(user_input)

        print(f"\n{GREEN}Agent:{RESET} {result['agent_response']}")
        print(f"{DIM}  status: {result['status']} | mode: {result['mode']}{RESET}\n")

        if result["status"] == "complete":
            print(f"{DIM}{'─' * 60}")
            print(f"  Session complete")
            print(f"{'─' * 60}{RESET}\n")


def main():
    parser = argparse.ArgumentParser(description="P6 Diagnostic Agent")
    parser.add_argument("--legacy", action="store_true",
                        help="Use legacy template-based agent")
    parser.add_argument("--no-llm", action="store_true",
                        help="Same as --legacy (backward compatibility)")
    parser.add_argument("--verbose", action="store_true",
                        help="Show tool calls in ReAct agent")
    parser.add_argument("--model", type=str, default="qwen2.5:7b",
                        help="Ollama model for ReAct agent (default: qwen2.5:7b)")
    args = parser.parse_args()

    if args.legacy or args.no_llm:
        _run_legacy()
    else:
        _run_react(model=args.model, verbose=args.verbose)


if __name__ == "__main__":
    main()
