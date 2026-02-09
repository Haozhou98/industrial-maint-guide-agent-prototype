"""
P6 Diagnostic Agent — Error Ranker (Goal 4)

Rule-based keyword matching algorithm that ranks CP-AM-MAG errors
by relevance to an operator's symptom description.

Two-stage pipeline:
  1. Keyword extraction from operator text
  2. Relevance scoring against each error's symptom index

Design: Deterministic, explainable, no LLM/embedding dependency.
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RankingResult:
    """Result of ranking a single error against operator input."""
    error_id: str
    error_name: str
    confidence: float
    matched_keywords: list = field(default_factory=list)
    reasoning: str = ""


class ErrorRanker:
    """Ranks candidate errors based on operator description.

    Loads structured error data (Goal 1 JSONL) and builds a keyword
    index for each error. Given an operator's symptom description,
    scores each error and returns ranked candidates.
    """

    # Keywords common across all errors (low diagnostic value)
    STOPWORDS = {
        "the", "a", "an", "is", "are", "was", "were", "it", "its",
        "i", "we", "my", "our", "me", "us", "you", "your",
        "and", "or", "but", "not", "no", "so", "if", "on", "in",
        "at", "to", "for", "of", "with", "from", "by", "as", "be",
        "do", "did", "does", "has", "have", "had", "can", "could",
        "just", "now", "still", "also", "very", "too", "there",
        "this", "that", "what", "which", "when", "where", "how",
        "some", "any", "all", "been", "being", "am", "will",
        "about", "up", "out", "off", "over", "then", "than",
        "don't", "doesn't", "didn", "won't", "can't", "cannot",
        "let", "see", "know", "think", "get", "got", "going",
    }

    def __init__(self, error_jsonl_path: str):
        """Load error data and build symptom index.

        Args:
            error_jsonl_path: Path to p6_errors_structured.jsonl
        """
        self.errors = self._load_errors(error_jsonl_path)
        self.symptom_index = self._build_symptom_index()

    def _load_errors(self, path: str) -> list:
        """Load error records from JSONL file."""
        errors = []
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    errors.append(json.loads(line))
        return errors

    def _build_symptom_index(self) -> dict:
        """Build keyword index for each error.

        Returns:
            dict keyed by error_id, each containing:
              - error_message_phrases: exact phrases from HMI messages (highest weight)
              - primary_keywords: error-specific distinguishing terms
              - sensor_keywords: sensor tags (BG5, BG7, BG8)
              - secondary_keywords: contextual/supporting terms
        """
        index = {}

        for error in self.errors:
            eid = error["error_id"]
            name = error["error_name"].lower().rstrip(".!").strip()

            entry = {
                "error_message_phrases": [],
                "primary_keywords": [],
                "sensor_keywords": [],
                "secondary_keywords": [],
            }

            # --- Error message phrases (from HMI text) ---
            # These are the exact phrases operators read from the screen
            entry["error_message_phrases"].append(name)

            # Extract the HMI message from operator_observation
            obs = error.get("operator_observation", "")
            hmi_match = re.search(r"'([^']+)'", obs)
            if hmi_match:
                full_msg = hmi_match.group(1).lower()
                entry["error_message_phrases"].append(full_msg)

            # --- Sensor keywords ---
            for step in error.get("diagnostic_steps", []):
                action = step.get("action", "").upper()
                sensors = re.findall(r"BG\d+", action)
                entry["sensor_keywords"].extend([s.lower() for s in sensors])

            # Also extract from root cause descriptions
            for rc in error.get("root_causes", []):
                cause_id = rc.get("cause_id", "")
                sensor = cause_id.split("-")[0] if "-" in cause_id else ""
                if sensor and sensor.lower().startswith("bg"):
                    if sensor.lower() not in entry["sensor_keywords"]:
                        entry["sensor_keywords"].append(sensor.lower())

            # --- Primary keywords (error-specific, high diagnostic value) ---
            if eid == "CP-AM-MAG-001":
                entry["primary_keywords"] = [
                    "pallet", "no pallet", "missing pallet", "pallet absent",
                    "pallet missing", "pallet gone", "no pallet present",
                    "pallet removed", "missing", "pallet problem",
                ]
            elif eid == "CP-AM-MAG-002":
                entry["primary_keywords"] = [
                    "front cover", "cover already", "part already",
                    "workpiece already", "already present", "part present",
                    "cover present", "workpiece present", "part on pallet",
                    "already on the pallet", "old part", "already",
                    "on the pallet", "cover on",
                ]
            elif eid == "CP-AM-MAG-003":
                entry["primary_keywords"] = [
                    "magazine empty", "empty magazine", "magazine is empty",
                    "no parts", "out of parts", "out of stock", "refill",
                    "run out", "ran out", "depleted", "supply empty",
                    "no workpieces", "empty",
                ]

            # --- Secondary keywords (supporting context, lower weight) ---
            entry["secondary_keywords"] = [
                "stopped", "halted", "error", "error message", "hmi",
                "red banner", "red error", "conveyor", "carrier",
                "cp-am-mag", "magazine", "magazine line",
            ]

            index[eid] = entry

        return index

    def rank_errors(self, operator_description: str, top_k: int = 3) -> list:
        """Rank errors by relevance to operator description.

        Args:
            operator_description: Operator's initial symptom report.
            top_k: Number of top candidates to return.

        Returns:
            List of RankingResult sorted by confidence (descending).
        """
        text_lower = operator_description.lower()
        extracted = self._extract_keywords(text_lower)

        results = []
        for error in self.errors:
            eid = error["error_id"]
            score_info = self._calculate_match_score(eid, text_lower, extracted)
            confidence = min(score_info["total"] / 100.0, 1.0)

            results.append(RankingResult(
                error_id=eid,
                error_name=error["error_name"],
                confidence=round(confidence, 2),
                matched_keywords=score_info["matched_keywords"],
                reasoning=score_info["reasoning"],
            ))

        results.sort(key=lambda r: r.confidence, reverse=True)
        return results[:top_k]

    def _extract_keywords(self, text: str) -> set:
        """Extract meaningful keywords from operator text.

        Tokenizes, lowercases, removes stopwords. Also preserves
        multi-word phrases for phrase matching.

        Args:
            text: Lowercased operator description.

        Returns:
            Set of extracted keyword tokens.
        """
        # Remove punctuation except hyphens (for sensor tags like BG-7)
        cleaned = re.sub(r"[^\w\s-]", " ", text)
        tokens = cleaned.split()
        keywords = {t for t in tokens if t not in self.STOPWORDS and len(t) > 1}
        return keywords

    def _calculate_match_score(self, error_id: str, text: str, keywords: set) -> dict:
        """Calculate relevance score for an error given operator text.

        Scoring breakdown (max ~105 points, normalized to 0-1):
          - Error message match:  40 points (exact HMI phrase in text)
          - Primary keywords:     30 points (first match 20, +5 each additional, cap 30)
          - Sensor mention:       15 points (BG5/BG7/BG8 tag match)
          - Secondary keywords:   15 points (5 each, cap 15)
          - Corroboration bonus:   5 points (when 3+ stages contribute)

        Args:
            error_id: The error to score against.
            text: Lowercased full operator text.
            keywords: Extracted keyword tokens.

        Returns:
            dict with total score, matched_keywords list, and reasoning string.
        """
        idx = self.symptom_index[error_id]
        score = 0
        matched = []
        reasons = []
        stages_with_score = 0

        # --- Stage 1: Error message phrase match (40 points) ---
        msg_score = 0
        for phrase in idx["error_message_phrases"]:
            if phrase in text:
                msg_score = 40
                matched.append(f"error_msg:'{phrase}'")
                reasons.append(f"Exact error message match: '{phrase}'")
                break
        score += msg_score
        if msg_score > 0:
            stages_with_score += 1

        # --- Stage 2: Primary keyword match (up to 30 points) ---
        pri_score = 0
        pri_matched = []
        for kw in idx["primary_keywords"]:
            if kw in text:
                pri_matched.append(kw)
        if pri_matched:
            # First match: 20 points, each additional: 5 points, cap at 30
            pri_score = min(20 + (len(pri_matched) - 1) * 5, 30)
            matched.extend([f"primary:'{k}'" for k in pri_matched])
            reasons.append(f"Primary keywords: {', '.join(pri_matched)}")
        score += pri_score
        if pri_score > 0:
            stages_with_score += 1

        # --- Stage 3: Sensor keyword match (up to 15 points) ---
        sen_score = 0
        for sensor in idx["sensor_keywords"]:
            if sensor in text:
                sen_score = 15
                matched.append(f"sensor:{sensor}")
                reasons.append(f"Sensor tag match: {sensor}")
                break
        score += sen_score
        if sen_score > 0:
            stages_with_score += 1

        # --- Stage 4: Secondary keyword match (up to 15 points) ---
        sec_score = 0
        sec_matched = []
        for kw in idx["secondary_keywords"]:
            if kw in text:
                sec_matched.append(kw)
        if sec_matched:
            # 5 points each, cap at 15
            sec_score = min(len(sec_matched) * 5, 15)
            matched.extend([f"secondary:'{k}'" for k in sec_matched[:5]])
            reasons.append(f"Supporting context: {', '.join(sec_matched[:5])}")
        score += sec_score
        if sec_score > 0:
            stages_with_score += 1

        # --- Stage 5: Corroboration bonus (5 points) ---
        if stages_with_score >= 3:
            score += 5
            reasons.append("Corroboration bonus (3+ evidence types)")

        reasoning = "; ".join(reasons) if reasons else "No matching keywords found"

        return {
            "total": score,
            "matched_keywords": matched,
            "reasoning": reasoning,
        }
