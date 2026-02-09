# Setup Summary: Goals 3 & 4 (Dialogue + Ranking)

**Date:** Feb 8, 2026  
**Status:** Ready for Claude Code execution  
**Deliverables:** 2 comprehensive prompt files for parallel execution

---

## What's New

### 1. RATIONALE-GOAL-2-SKIPPED.md

**Explains why Goal 2 (Error Taxonomy) is deferred:**

Key points:
- Single-module prototype (CP-AM-MAG only) doesn't need hierarchical taxonomy
- Taxonomy designed for multi-system scenarios (CP-F-LINEAR, CP-F-BRANCH, CP-F-ASRS32 later)
- 3 errors can be handled without classification hierarchy
- Deferring Goal 2 keeps prototype lean and accelerates delivery
- Goal 2 will be revisited when scaling to multiple systems

**Read this first to understand the decision.**

---

### 2. PROMPT-003-DIALOGUE-TEMPLATES.md

**Goal 3: Define structured dialogue phases, agent prompts, and branching logic**

**What it covers:**
- 5 dialogue phases (Greeting → Observation → Evidence → Hypothesis → Resolution)
- LLM prompt templates for each phase (system prompts + example utterances)
- Branching decision tree (how conversation adapts based on operator responses)
- 6 complete example end-to-end dialogues (showing different root causes and paths)

**Expected Outputs:**
1. `p6_dialogue_phases.md` — Phase definitions with purpose/role/outcomes
2. `p6_dialogue_prompts.md` — LLM system prompts ready to copy into dialogue engine
3. `p6_dialogue_branching_and_examples.md` — Decision tree + 6 full dialogues

**Estimated Duration:** 3-4 hours

**Key Design:**
- Templates prevent LLM hallucination (agent stays within guardrails)
- Each phase has clear entry/exit criteria
- Branching is deterministic (based on sensor states)
- Examples demonstrate <5 turn dialogue targets

---

### 3. PROMPT-004-RANKING-AND-MATCHING.md

**Goal 4: Implement algorithm to match operator descriptions to errors and rank candidates**

**What it covers:**
- Two-stage matching pipeline (keyword extraction → relevance ranking)
- Rule-based matching algorithm (deterministic, explainable)
- ErrorRanker class design (loads Goal 1 data, performs matching)
- Symptom keyword index (maps symptoms to each error)
- Comprehensive test suite (clear descriptions, ambiguous cases, edge cases)

**Expected Outputs:**
1. `src/error_ranker.py` — ErrorRanker class implementation
2. `tests/test_ranking.py` — Test suite with 15+ test cases

**Estimated Duration:** 3-4 hours

**Key Design:**
- Simple rule-based approach (keyword scoring) rather than embeddings
- Deterministic and explainable (can debug failures)
- Normalized confidence scores (0-1 range)
- Handles ambiguity gracefully (dialogue can ask clarifying questions)

---

## Why These Two Goals Together?

Goals 3 & 4 are **tightly coupled**:

**Goal 4 (Ranking)** outputs:
```
[
  RankingResult(
    error_id="CP-AM-MAG-001",
    error_name="No pallet present",
    confidence=0.95
  ),
  ...
]
```

**Goal 3 (Dialogue)** consumes this:
- In Phase 2, after operator describes problem, ranker identifies top candidate(s)
- Dialogue templates know which diagnostic_steps to ask about
- Branching logic uses error_id to navigate through diagnostic paths

**Together:** Operator describes error → Ranker identifies candidates → Dialogue guides evidence gathering

---

## How to Execute

### Option A: Sequential (Goal 3 First)
```
1. Read PROMPT-003-DIALOGUE-TEMPLATES.md completely
2. Execute Goal 3 in Claude Code
3. After Goal 3 done, read PROMPT-004-RANKING-AND-MATCHING.md
4. Execute Goal 4 in Claude Code
```

### Option B: Parallel (Both Goals)
```
1. Read both PROMPT-003 and PROMPT-004
2. Send both prompts to Claude Code or different Claude Code sessions
3. Execute in parallel (they don't block each other)
4. Integrate results in Goal 5
```

**Recommendation:** Sequential (Goal 3 first) unless you have 2 parallel Claude Code sessions available. Goal 3 defines dialogue structure; Goal 4 defines matching. It's easier to design ranking after understanding dialogue structure.

---

## File Manifest

```
p6-diagnostic-agent/
├── RATIONALE-GOAL-2-SKIPPED.md         [NEW] Explains deferred Goal 2
├── PROMPT-003-DIALOGUE-TEMPLATES.md    [NEW] Goal 3 specification (14.3 KB)
├── PROMPT-004-RANKING-AND-MATCHING.md  [NEW] Goal 4 specification (14.3 KB)
├── P6-PROTOTYPE-ROADMAP.md             [UPDATED] Timeline updated (Goal 2 removed)
├── README.md                           [UPDATED] Status table updated
└── [other files from initial setup]
```

---

## Next Steps

1. **Notify Claude Code** to read `RATIONALE-GOAL-2-SKIPPED.md` first (explains the change)
2. **Send Goal 3 Prompt:**
   ```
   "Please read PROMPT-003-DIALOGUE-TEMPLATES.md completely.
   This defines the 5-phase dialogue structure, LLM prompts, branching logic, 
   and example dialogues. When you're ready, let me know any clarifying questions,
   then execute the task."
   ```
3. **After Goal 3 Complete:** Send Goal 4 Prompt

---

## Success Metrics

### Goal 3 Success:
- [ ] All 5 dialogue phases defined with clear purpose
- [ ] System prompts are ready to copy into LLM
- [ ] Branching tree covers all 3 CP-AM-MAG errors
- [ ] 6 example dialogues (2 per error), all <5 turns
- [ ] Examples show different operator communication styles and diagnostic paths

### Goal 4 Success:
- [ ] ErrorRanker class loads Goal 1 JSONL without errors
- [ ] rank_errors() returns confident matches for clear descriptions
- [ ] Handles ambiguous input gracefully
- [ ] Test suite passes 100% (15+ test cases)
- [ ] Confidence scores are normalized 0-1
- [ ] Reasoning is human-readable (for dialogue debugging)

---

## Key Files to Reference

- `data/p6_errors_structured.jsonl` — Goal 1 output (use as reference for Goal 3 & 4)
- `docs/p6_dialogue_examples.md` — Goal 1 output (reference for Goal 3 branching)
- `/Users/thewingman-hz/projects/p6-diagnostic-agent/source_material/error-solution-pairs-complete-doc.md` — Original source (reference for sensor states, diagnostic steps)

---

## Questions?

- **On Goal 2 Decision:** See `RATIONALE-GOAL-2-SKIPPED.md`
- **On Goal 3 Scope:** See "Task Definition" section in PROMPT-003-DIALOGUE-TEMPLATES.md
- **On Goal 4 Design:** See "Implementation Notes" section in PROMPT-004-RANKING-AND-MATCHING.md

---

**Created by:** Wingman  
**Project:** P6 Diagnostic Agent Prototype  
**Ready for:** Claude Code execution
