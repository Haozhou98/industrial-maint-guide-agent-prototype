"""
P6 Diagnostic Agent — LangChain Tools

Three tools that wrap existing deterministic logic for use by the ReAct agent:
  1. rank_errors — keyword-based error ranking
  2. get_evidence_checklist — evidence requirements for a given error
  3. determine_root_cause — root cause determination from evidence
"""

import json
import sys
from pathlib import Path

from langchain_core.tools import tool

# Ensure src/ is importable
sys.path.insert(0, str(Path(__file__).parent))

from error_ranker import ErrorRanker

# --- Singleton data loading ---

DATA_DIR = Path(__file__).parent.parent / "data"
_ERROR_JSONL = str(DATA_DIR / "p6_errors_structured.jsonl")
_EVIDENCE_JSON = str(DATA_DIR / "p6_evidence_requirements.json")

_ranker = ErrorRanker(_ERROR_JSONL)
_errors = {e["error_id"]: e for e in _ranker.errors}

with open(_EVIDENCE_JSON, "r") as _f:
    _evidence_reqs = {entry["error_id"]: entry for entry in json.load(_f)}


# --- Tool 1: rank_errors ---

@tool
def rank_errors(operator_description: str) -> str:
    """Rank CP-AM-MAG errors by relevance to the operator's symptom description.

    Use this when the operator describes what they're seeing (error messages,
    symptoms, sensor tags). Returns ranked candidates with confidence scores.

    Args:
        operator_description: The operator's description of what they see or
            the error message text.
    """
    candidates = _ranker.rank_errors(operator_description, top_k=3)

    lines = []
    for i, c in enumerate(candidates, 1):
        lines.append(f"{i}. {c.error_id} — {c.error_name}")
        lines.append(f"   Confidence: {c.confidence:.0%}")
        if c.matched_keywords:
            lines.append(f"   Matched: {', '.join(c.matched_keywords)}")
        lines.append(f"   Reasoning: {c.reasoning}")
    return "\n".join(lines)


# --- Tool 2: get_evidence_checklist ---

@tool
def get_evidence_checklist(error_id: str) -> str:
    """Get the evidence checklist for a specific error.

    Use this after identifying which error the operator is experiencing.
    Returns the physical checks and sensor checks to ask the operator about.

    Args:
        error_id: The error ID, e.g. 'CP-AM-MAG-001', 'CP-AM-MAG-002',
            or 'CP-AM-MAG-003'.
    """
    if error_id not in _evidence_reqs:
        return f"Unknown error ID: {error_id}. Valid IDs: {', '.join(sorted(_evidence_reqs.keys()))}"

    ev = _evidence_reqs[error_id]
    error = _errors[error_id]

    lines = [f"Error: {error['error_name']} ({error_id})"]
    lines.append("")

    # Sensor tag for this error
    sensor_map = {
        "CP-AM-MAG-001": "BG7",
        "CP-AM-MAG-002": "BG8",
        "CP-AM-MAG-003": "BG5",
    }
    lines.append(f"Sensor tag: {sensor_map.get(error_id, 'unknown')}")
    lines.append("")

    lines.append("Evidence to collect:")
    for req in ev["evidence_requirements"]:
        lines.append(f"  - {req['evidence_id']}: {req['name']}")
        lines.append(f"    Question: {req['question']}")

    return "\n".join(lines)


# --- Tool 3: determine_root_cause ---

@tool
def determine_root_cause(error_id: str, physical_state: str, sensor_state: str) -> str:
    """Determine the root cause based on physical and sensor evidence.

    Use this after collecting evidence from the operator. Combines the physical
    observation and sensor LED status to identify the root cause and provide
    resolution steps.

    Args:
        error_id: The error ID, e.g. 'CP-AM-MAG-001'.
        physical_state: What the operator sees physically — 'present', 'absent',
            or 'partial'.
        sensor_state: The sensor LED status — 'on' or 'off'.
    """
    if error_id not in _errors:
        return f"Unknown error ID: {error_id}. Valid IDs: {', '.join(sorted(_errors.keys()))}"

    physical = physical_state.strip().lower()
    sensor = sensor_state.strip().lower()

    error = _errors[error_id]

    # Determine root cause using the same logic as DiagnosticAgent
    root_cause_id = None
    if error_id == "CP-AM-MAG-001":
        if physical == "absent" and sensor == "off":
            root_cause_id = "BG7-01"
        elif physical in ("present", "partial") and sensor == "off":
            root_cause_id = "BG7-02"
    elif error_id == "CP-AM-MAG-002":
        if physical in ("present", "partial") and sensor == "on":
            root_cause_id = "BG8-01"
        elif physical == "absent" and sensor == "on":
            root_cause_id = "BG8-02"
    elif error_id == "CP-AM-MAG-003":
        if physical == "absent" and sensor == "off":
            root_cause_id = "BG5-01"
        elif physical in ("present", "partial") and sensor == "off":
            root_cause_id = "BG5-02"

    # Fallback to high-likelihood cause
    if root_cause_id is None:
        root_cause_id = error["root_causes"][0]["cause_id"]

    # Find resolution
    resolution = None
    for res in error["resolutions"]:
        if res["root_cause_ref"] == root_cause_id:
            resolution = res
            break
    if resolution is None:
        resolution = error["resolutions"][0]

    # Find root cause description
    cause_desc = ""
    for rc in error["root_causes"]:
        if rc["cause_id"] == root_cause_id:
            cause_desc = rc["description"]
            break

    lines = [f"Root cause: {root_cause_id} — {resolution['root_cause']}"]
    lines.append(f"Description: {cause_desc}")
    lines.append("")
    lines.append("Resolution steps:")
    for i, step in enumerate(resolution["steps"], 1):
        lines.append(f"  {i}. {step}")

    return "\n".join(lines)


# Collect all tools for the agent
ALL_TOOLS = [rank_errors, get_evidence_checklist, determine_root_cause]
