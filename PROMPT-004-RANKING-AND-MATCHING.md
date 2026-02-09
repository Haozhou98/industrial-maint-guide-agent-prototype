# PROMPT-004: Ranking & Error Matching
## Goal 4 — Implement Algorithm to Match Operator Descriptions to Errors and Rank Candidates

**Status:** Ready for execution  
**Estimated Duration:** 3-4 hours  
**Dependencies:** Goal 1 (p6_errors_structured.jsonl) + Goal 3 (dialogue templates)  
**Deliverables:** 2 files (implementation + tests)

---

## Context

When an operator first reports a problem ("The magazine line stopped and there's an error on the HMI"), the agent needs to quickly identify which of the 3 CP-AM-MAG errors they're experiencing. Goal 4 builds the **matching and ranking engine** that does this.

**Why Matching Matters?**
- First impression shapes the entire diagnosis
- Wrong initial error candidate wastes turns asking irrelevant evidence questions
- Operator wants fast, accurate guidance (not guessing)
- Success metric: <5 dialogue turns (accurate matching helps)

**Scope:**
- Parse operator's initial description (extract key phrases, symptoms)
- Compare against error definitions from Goal 1
- Rank candidates by relevance (confidence scores)
- Return top-N errors to guide dialogue
- Test on realistic operator descriptions

**What's OUT of Scope:**
- Full dialogue engine (that's Goal 5-6)
- LLM-based semantic understanding (Phase 1 will do that)
- Real-time learning or model updates (out of prototype scope)

---

## Task Definition

### 1. Design the Matching Algorithm

Create a **two-stage matching pipeline:**

**Stage 1: Keyword Extraction & Symptom Matching**
```
Input: Operator description
  "The conveyor stopped and the HMI says 'No pallet present'"
  
↓ Extract keywords

Extracted symptoms:
  - error_message: "No pallet present"
  - equipment_state: "stopped"
  - error_indicator: "HMI message"

↓ Match against error database (from Goal 1)

Candidates:
  - CP-AM-MAG-001: "No pallet present." ← EXACT MATCH (high confidence)
  - CP-AM-MAG-002: "Front cover already present!" ← NO MATCH
  - CP-AM-MAG-003: "Magazine is empty!" ← NO MATCH
```

**Stage 2: Relevance Ranking**
```
For each candidate error, calculate relevance score based on:

1. Error Name Match (40 points)
   - Exact match: "No pallet present" = 40
   - Partial match: "pallet" mentioned: 20
   - No match: 0

2. Symptom Keywords (30 points)
   - Mentions sensor ("BG7"): +10
   - Mentions error message on HMI: +10
   - Mentions conveyor stopped: +10

3. Pre-condition Alignment (20 points)
   - Mentions carrier/pallet context: +20
   - Generic "something broken": +0

4. Confidence Boost/Penalty (10 points)
   - Multiple corroborating details: +5
   - Contradictory details: -5
   - Unknown: 0

Final Score = (error_name_match + symptoms + precondition + confidence) / 100
Rank by descending score
```

**Algorithm Selection Rationale:**

We use **rule-based keyword matching** (not embeddings/LLM) because:
- ✅ Deterministic (same input → same output)
- ✅ Explainable (we can show *why* we ranked in this order)
- ✅ Fast (no LLM API calls)
- ✅ Sufficient for 3 errors (if we had 50+ errors, embedding-based would be better)
- ✅ Works even with operator's varied language (e.g., "pallet" vs "platform" vs "carrier base")

---

### 2. Implement the Ranker Class

Build a Python class `ErrorRanker` that loads Goal 1 data and performs matching.

**Class Structure:**

```python
class ErrorRanker:
    """Ranks candidate errors based on operator description."""
    
    def __init__(self, error_jsonl_path):
        """Load error data from Goal 1."""
        self.errors = load_jsonl(error_jsonl_path)
        self.symptom_keywords = self._build_symptom_index()
    
    def _build_symptom_index(self):
        """Create searchable index of symptoms per error.
        
        Returns:
            dict: {error_id: {keywords: [...], sensors: [...], ...}}
        """
        # Extract all symptom keywords from error_data
        # For "No pallet present" error, keywords = ["pallet", "carrier", "BG7", ...]
        pass
    
    def rank_errors(self, operator_description: str, top_k=3):
        """Rank errors by relevance to operator description.
        
        Args:
            operator_description: Operator's initial complaint
            top_k: Return top-N candidates (default 3)
        
        Returns:
            List[RankingResult]
                RankingResult:
                    - error_id: "CP-AM-MAG-001"
                    - error_name: "No pallet present"
                    - confidence: 0.95  (0-1 scale)
                    - matched_keywords: ["pallet", "error message"]
                    - reasoning: "Exact match on error name + HMI mention"
        """
        pass
    
    def _extract_keywords(self, text):
        """Extract symptom keywords from operator text."""
        # Tokenize, normalize, filter stopwords
        pass
    
    def _calculate_match_score(self, error, keywords):
        """Calculate relevance score for error given keywords.
        
        Scoring breakdown:
        - Error name match: 40 points
        - Symptom keywords: 30 points
        - Pre-condition alignment: 20 points
        - Confidence factor: 10 points
        """
        pass
```

**Example Usage:**

```python
ranker = ErrorRanker("data/p6_errors_structured.jsonl")

# Operator says:
operator_input = "The conveyor stopped and the HMI displays 'No pallet present! Check sensor BG7.'"

# Rank errors
candidates = ranker.rank_errors(operator_input, top_k=3)

# Output:
# [
#   RankingResult(
#     error_id="CP-AM-MAG-001",
#     error_name="No pallet present",
#     confidence=0.95,
#     matched_keywords=["pallet", "HMI", "error", "BG7"],
#     reasoning="Exact match on error name + sensor mention + HMI confirmation"
#   ),
#   RankingResult(
#     error_id="CP-AM-MAG-003",
#     error_name="Magazine is empty",
#     confidence=0.15,
#     matched_keywords=["error"],
#     reasoning="Generic error mention, but low relevance to pallet/BG7"
#   ),
#   ...
# ]
```

---

### 3. Define Keyword Index

Create a structured keyword index mapping symptoms to errors. This drives the matching algorithm.

**Symptom Index Structure:**

```yaml
CP-AM-MAG-001:
  error_name: "No pallet present"
  primary_keywords:
    - "pallet"
    - "no pallet"
    - "missing pallet"
    - "pallet absent"
  secondary_keywords:
    - "carrier"
    - "conveyor"
    - "stopped"
  sensor_keywords:
    - "BG7"
    - "pallet present sensor"
  error_message_keywords:
    - "No pallet present"
    - "Check pallet/sensor BG7"

CP-AM-MAG-002:
  error_name: "Front cover already present"
  primary_keywords:
    - "part present"
    - "front cover"
    - "workpiece already"
    - "part already"
  secondary_keywords:
    - "carrier"
    - "stopped"
    - "halted"
  sensor_keywords:
    - "BG8"
    - "cover detection"
    - "part detection"
  error_message_keywords:
    - "Front cover already present"
    - "Check workpiece/sensor BG8"

CP-AM-MAG-003:
  error_name: "Magazine is empty"
  primary_keywords:
    - "magazine empty"
    - "no parts"
    - "empty magazine"
    - "out of stock"
  secondary_keywords:
    - "refill"
    - "supply"
    - "inventory"
  sensor_keywords:
    - "BG5"
    - "magazine full sensor"
    - "stock sensor"
  error_message_keywords:
    - "Magazine is empty"
    - "Please refill or check sensor BG5"
```

**Scoring Weight Assignments:**

- Primary keyword match: +15 points
- Secondary keyword match: +5 points
- Sensor mention match: +10 points
- Error message match: +40 points (verbatim from HMI)
- Each corroborating detail: +5 points (cumulative, capped at 20)

Final score = sum of matched point values, normalized to 0-1.

---

### 4. Build Test Suite

Create comprehensive tests covering realistic operator descriptions and edge cases.

**Test Cases:**

```python
# Test Group 1: Clear, Direct Descriptions
test_data = [
    {
        "operator_input": "The conveyor is stopped. The HMI says 'No pallet present! Check pallet/sensor BG7.'",
        "expected_top_error": "CP-AM-MAG-001",
        "min_confidence": 0.90,
        "description": "Verbatim error message + context"
    },
    {
        "operator_input": "Magazine is empty error. We need to refill the supply.",
        "expected_top_error": "CP-AM-MAG-003",
        "min_confidence": 0.85,
        "description": "Clear symptom description"
    },
]

# Test Group 2: Vague or Partial Descriptions
test_data_ambiguous = [
    {
        "operator_input": "Something's wrong with the magazine line. It won't move.",
        "expected_top_error": "CP-AM-MAG-003",  # Or 001/002 (ambiguous)
        "min_confidence": 0.50,  # Lower threshold for ambiguous inputs
        "description": "Vague description—ranker should still pick most likely"
    },
    {
        "operator_input": "There's a red error on the screen but I can't read it.",
        "expected_top_error": None,  # Tie or all low confidence
        "min_confidence": 0.30,
        "description": "No specific keywords—dialogue will need to clarify"
    },
]

# Test Group 3: Partial Information
test_data_partial = [
    {
        "operator_input": "BG7 LED is off and the line is blocked.",
        "expected_top_error": "CP-AM-MAG-001",
        "min_confidence": 0.80,
        "description": "Sensor mention (BG7) narrows it down correctly"
    },
    {
        "operator_input": "Something about parts already being on the pallet.",
        "expected_top_error": "CP-AM-MAG-002",
        "min_confidence": 0.75,
        "description": "Partial description of root cause"
    },
]

# Test Group 4: Edge Cases
test_data_edge = [
    {
        "operator_input": "Everything is fine. Machine is working normally.",
        "expected_top_error": None,  # No error
        "min_confidence": 0.0,
        "description": "No error condition (confidence all <0.3)"
    },
    {
        "operator_input": "CP-AM-MAG, CP-F-LINEAR, and everything has a pallet problem.",
        "expected_top_error": "CP-AM-MAG-001",
        "min_confidence": 0.70,
        "description": "Multi-system mention—should still rank CP-AM-MAG correctly"
    },
]
```

**Test Execution:**

```python
def test_error_ranking():
    ranker = ErrorRanker("data/p6_errors_structured.jsonl")
    
    for test in test_data:
        result = ranker.rank_errors(test["operator_input"], top_k=1)[0]
        
        assert result.error_id == test["expected_top_error"], \
            f"Expected {test['expected_top_error']}, got {result.error_id}"
        assert result.confidence >= test["min_confidence"], \
            f"Confidence {result.confidence} < {test['min_confidence']}"
        
        print(f"✓ {test['description']}")
        print(f"  Input: {test['operator_input']}")
        print(f"  Matched: {result.error_name} (confidence: {result.confidence:.2f})")
```

---

## Expected Outcomes

### Deliverable 1: `src/error_ranker.py`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/src/error_ranker.py`
- Content: ErrorRanker class implementation
- Key methods:
  - `__init__(error_jsonl_path)`
  - `rank_errors(operator_description, top_k=3)`
  - `_extract_keywords(text)`
  - `_calculate_match_score(error, keywords)`
- Dependencies: Must work with Goal 1 JSON structure
- Testing: Can be imported and used immediately

### Deliverable 2: `tests/test_ranking.py`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/tests/test_ranking.py`
- Content: Comprehensive test suite
- Test groups:
  - Clear/direct descriptions (high confidence)
  - Vague/ambiguous descriptions
  - Partial information
  - Edge cases
- Metrics: Test pass rate, confidence distribution, example outputs

---

## Implementation Notes

### Algorithm Simplicity

We intentionally keep the matching algorithm **simple and rule-based**:

```python
# ✅ Do this (clear, explainable):
score = 0
if "no pallet" in description:
    score += 40
if "BG7" in description:
    score += 10
if "HMI" in description or "error message" in description:
    score += 20

# ❌ Don't do this (black-box):
embedding = embed(description)
similarity = cosine_similarity(embedding, error_embeddings)
```

**Why?**
- Prototype stage: explainability > sophistication
- If matching fails, we can debug rule-by-rule
- Future goals can add LLM-based ranking if needed

### Handling Ambiguity

When multiple errors have similar confidence:

```python
# If top 2 errors are within 5% confidence:
if candidates[0].confidence - candidates[1].confidence < 0.05:
    # Mark as ambiguous
    candidates[0].ambiguity = "high"
    
    # In dialogue, agent will ask clarifying question:
    # "I'm seeing two possible errors. Let me ask..."
```

### Referencing Goal 1 Data

```python
# Load errors from Goal 1:
with open("data/p6_errors_structured.jsonl") as f:
    for line in f:
        error = json.loads(line)
        # error has: error_id, error_name, root_causes, diagnostic_steps, etc.
```

---

## Success Criteria

✅ **Functional Implementation**
- [ ] ErrorRanker class loads Goal 1 JSONL without errors
- [ ] rank_errors() returns List[RankingResult] with error_id, confidence, reasoning
- [ ] Confidence scores are in 0-1 range (normalized)
- [ ] Top-k parameter works (returns exactly k results)

✅ **Accurate Matching**
- [ ] Clear descriptions (>90% confidence on top error)
- [ ] Vague descriptions (agent can still ask follow-ups without wrong error)
- [ ] Edge cases handled (no errors crash on unexpected input)
- [ ] Test pass rate: 100% (all cases in test suite pass)

✅ **Well-Designed for Dialogue Integration**
- [ ] Reasoning is human-readable ("Matched keywords: pallet, BG7, error message")
- [ ] Low-confidence results are flagged (dialogue knows to ask more questions)
- [ ] Return format is compatible with Goal 3 dialogue templates

---

## Questions Before Starting

- Should we support typos in operator input? (e.g., "palet" vs "pallet") — if yes, use fuzzy matching
- For "no error detected" case, what threshold? (confidence <0.3 = no match?)
- Should we track which keywords matched (for dialogue reference)?

---

## Next Steps (After This Goal)

Once deliverables are validated:
1. Run all tests: `pytest tests/test_ranking.py -v`
2. Commit: `git add . && git commit -m "Goal 4: Error ranking and matching complete"`
3. Hand off to Goal 5 (Evidence Collection)

---

**Last Updated:** Feb 8, 2026  
**Author:** Wingman  
**Project:** P6 Diagnostic Agent Prototype
