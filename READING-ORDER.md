# Reading Order: P6 Diagnostic Agent Prototype

**Quick Navigation for Understanding the Project**

---

## If You Have 5 Minutes

Read these files in order:

1. **README.md** (2 min)
   - Project overview
   - Quick goals summary
   - How to navigate

2. **FINAL-SYSTEM-OVERVIEW.md** (3 min, skim the example interaction section)
   - See what the agent will actually do
   - Real dialogue example showing operator + agent interaction

---

## If You Have 15 Minutes

Read these:

1. **README.md** (2 min)

2. **FINAL-SYSTEM-OVERVIEW.md** (8 min)
   - Architecture diagram
   - Example interaction (shows entire flow)
   - Component flow (how all 6 goals connect)

3. **RATIONALE-GOAL-2-SKIPPED.md** (5 min)
   - Why we're not building Error Taxonomy yet
   - When we'll add it back (post-prototype)

---

## If You Have 30 Minutes

Complete overview:

1. **README.md** (2 min)

2. **FINAL-SYSTEM-OVERVIEW.md** (10 min - read fully)
   - All sections
   - Example interaction
   - Success metrics

3. **P6-PROTOTYPE-ROADMAP.md** (8 min)
   - All 6 goals broken down
   - Timeline
   - How each goal feeds into the next

4. **RATIONALE-GOAL-2-SKIPPED.md** (5 min)

5. **GOALS-3-4-SETUP.md** (5 min)
   - Why Goals 3 & 4 are grouped
   - How they work together

---

## If You're Handing Off to Claude Code

Read in this order:

1. **README.md** (understand project scope)

2. **FINAL-SYSTEM-OVERVIEW.md** (understand architecture)

3. **GOALS-3-4-SETUP.md** (understand which goals are active)

4. **Then read the specific PROMPT file:**
   - `PROMPT-003-DIALOGUE-TEMPLATES.md` (Goal 3)
   - `PROMPT-004-RANKING-AND-MATCHING.md` (Goal 4)
   - `PROMPT-005-EVIDENCE-COLLECTION.md` (Goal 5)
   - `PROMPT-006-INTEGRATION-AND-TESTING.md` (Goal 6)

---

## If You're Building/Debugging

Reference order:

1. **P6-PROTOTYPE-ROADMAP.md** (understand your current goal in context of all 6)

2. **FINAL-SYSTEM-OVERVIEW.md** (reference architecture when integrating)

3. **Your specific PROMPT file** (detailed task specification)

4. **p6_errors_structured.jsonl** (reference data from Goal 1)

5. **docs/** directory (reference outputs from previous goals)

---

## Project File Organization

```
p6-diagnostic-agent/

UNDERSTANDING DOCUMENTS (Read these first):
├── README.md                              ← Start here
├── FINAL-SYSTEM-OVERVIEW.md               ← Shows full system architecture
├── P6-PROTOTYPE-ROADMAP.md                ← All 6 goals explained
├── RATIONALE-GOAL-2-SKIPPED.md            ← Why we skip Goal 2
└── GOALS-3-4-SETUP.md                     ← Why Goals 3 & 4 together

EXECUTABLE PROMPTS (Send to Claude Code):
├── PROMPT-001-DATA-STRUCTURING.md         [DONE]
├── PROMPT-003-DIALOGUE-TEMPLATES.md       [Ready]
├── PROMPT-004-RANKING-AND-MATCHING.md     [Ready]
├── PROMPT-005-EVIDENCE-COLLECTION.md      [Ready]
└── PROMPT-006-INTEGRATION-AND-TESTING.md  [Ready]

DATA & OUTPUTS (Reference files):
├── data/
│   ├── p6_errors_structured.jsonl         [Goal 1 output]
│   └── p6_evidence_requirements.json       [Goal 5 output - to build]
├── docs/
│   ├── p6_dialogue_phases.md               [Goal 3 output - to build]
│   ├── p6_dialogue_prompts.md              [Goal 3 output - to build]
│   ├── p6_dialogue_branching_and_examples.md [Goal 3 output - to build]
│   └── p6_evidence_collection_flows.md     [Goal 5 output - to build]
├── src/
│   ├── error_ranker.py                    [Goal 4 output - to build]
│   ├── diagnostic_agent.py                [Goal 6 output - to build]
│   └── conversation_state.py              [Goal 6 output - to build]
└── tests/
    ├── test_ranking.py                    [Goal 4 output - to build]
    └── test_e2e_scenarios.py              [Goal 6 output - to build]
```

---

## Quick Reference: What Each Goal Does

| Goal | What It Does | Files |
|------|--------------|-------|
| 1 | Structure 3 errors into JSON | data/p6_errors_structured.jsonl |
| 3 | Design 5-phase dialogue + LLM prompts | docs/p6_dialogue_*.md |
| 4 | Build error matching algorithm | src/error_ranker.py |
| 5 | Define evidence collection logic | data/p6_evidence_requirements.json |
| 6 | Assemble working agent + tests | src/diagnostic_agent.py, tests/ |

---

## Understanding the Final System

**Key Concepts in Order:**

1. **Errors** (Goal 1)
   - We have 3 CP-AM-MAG errors
   - Each has root causes, diagnostic steps, and resolution

2. **Dialogue Flow** (Goal 3)
   - 5 phases guide the conversation
   - LLM stays within structured templates

3. **Matching** (Goal 4)
   - When operator describes problem, we rank which error it is
   - Uses keyword matching (deterministic, fast)

4. **Evidence** (Goal 5)
   - For each error, we know what questions to ask
   - We validate when we have enough information

5. **Integration** (Goal 6)
   - All pieces work together in DiagnosticAgent
   - You interact with the agent like talking to a person
   - Agent guides you to fix the problem

---

## How to Navigate This Project

- **Just starting?** Read README.md + FINAL-SYSTEM-OVERVIEW.md
- **Understanding architecture?** Read P6-PROTOTYPE-ROADMAP.md
- **Sending to Claude Code?** Read the specific PROMPT file
- **Debugging/Building?** Check READING-ORDER.md (this file) + specific PROMPT
- **Referencing data?** Look in data/ and docs/ directories

---

## Success Metrics (What We're Aiming For)

- Root-cause diagnosis accuracy: **>85%**
- Dialogue turns: **<5 (typical 3-4)**
- Time to resolution: **<3 minutes**
- Solution success rate: **>95%**

---

**Created:** Feb 8, 2026  
**Last Updated:** Feb 8, 2026  
**Project:** P6 Diagnostic Agent Prototype
