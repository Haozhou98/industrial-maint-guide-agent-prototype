# P6: Interactive Diagnostic Agent for Equipment Maintenance Support

**Project Type:** Research Prototype  
**Phase:** Ideation → Implementation (90 days, Feb 28 - Apr 30, 2026)  
**Status:** Goal 1 (Data Structuring) — Ready for execution

---

## Quick Start

### For Developers (Claude Code)

1. **Read the roadmap** to understand the 6-goal progression:
   ```bash
   cat P6-PROTOTYPE-ROADMAP.md
   ```

2. **Start with the Next Goal:**
   - Read `RATIONALE-GOAL-2-SKIPPED.md` (explains why Goal 2 is deferred)
   - Proceed to `PROMPT-003-DIALOGUE-TEMPLATES.md` and/or `PROMPT-004-RANKING-AND-MATCHING.md`

3. **Prompt Files in Order:**
   - `PROMPT-001-DATA-STRUCTURING.md` — Goal 1 (completed → follow-up)
   - `PROMPT-003-DIALOGUE-TEMPLATES.md` — Goal 3 (active → execute)
   - `PROMPT-004-RANKING-AND-MATCHING.md` — Goal 4 (active → execute)
   - `PROMPT-005-EVIDENCE-COLLECTION.md` — Goal 5 (ready → execute)
   - `PROMPT-006-INTEGRATION-AND-TESTING.md` — Goal 6 (ready → execute)
   - *Goal 2 (Error Taxonomy) deferred to post-prototype*

### For Hal (Project Owner)

- Review roadmap: `P6-PROTOTYPE-ROADMAP.md`
- Check on progress via git commits
- Provide feedback on deliverables

---

## Project Structure

```
p6-diagnostic-agent/
├── README.md                              # This file
├── P6-PROTOTYPE-ROADMAP.md                # 6-goal decomposition + timeline
├── PROMPT-001-DATA-STRUCTURING.md         # Goal 1 specification
├── PROMPT-002-ERROR-TAXONOMY.md           # Goal 2 specification (coming)
│
├── data/
│   ├── raw/
│   │   └── CP-AM-MAG/                     # Source material (symlink to Desktop)
│   ├── processed/
│   │   └── p6_errors_structured.jsonl     # Goal 1 output
│   └── README.md
│
├── src/                                   # Code (Goals 4-6)
│   ├── error_ranker.py
│   ├── evidence_collector.py
│   ├── diagnostic_agent.py
│   └── __init__.py
│
├── tests/                                 # Tests (each goal)
│   ├── test_ranking.py
│   ├── test_e2e_scenarios.py
│   └── README.md
│
├── docs/                                  # Documentation (Goals 1-3)
│   ├── p6_error_schema.md                 # Goal 1 output
│   ├── p6_dialogue_examples.md            # Goal 1 output
│   ├── p6_error_taxonomy.md               # Goal 2 output (coming)
│   ├── p6_dialogue_templates.md           # Goal 3 output (coming)
│   └── README.md
│
└── .gitignore                             # Standard
```

---

## Goals at a Glance

| # | Goal | Timeline | Status |
|---|------|----------|--------|
| 1 | **Data Structuring** | Week 1 | ✅ Complete → Standby |
| 2 | **Error Taxonomy** | — | ⏸️ Deferred (post-prototype) |
| 3 | **Dialogue Templates** | Week 1-2 | 📋 Prompt Ready |
| 4 | **Ranking & Matching** | Week 2 | 📋 Prompt Ready |
| 5 | **Evidence Collection** | Week 2-3 | 📋 Prompt Ready |
| 6 | **Integration & Testing** | Week 3 | 📋 Prompt Ready |

---

## Source Material

**Location:** `/Users/thewingman-hz/Desktop/CP-AM-MAG/`

**Contents:**
- `error-solution-pairs-complete-doc.md` — 3 error definitions with step-by-step solutions
- `CP-AM-MAG Specs and Manual.pdf` — Equipment manual
- `images/` — HMI screenshots and I/O module photos

**Errors:**
1. "No pallet present." (BG7 sensor)
2. "Front cover already present!" (BG8 sensor)
3. "Magazine is empty!" (BG5 sensor)

---

## How to Navigate This Project

### You're a Developer
- Start with `PROMPT-001-DATA-STRUCTURING.md`
- Read it entirely before asking clarifying questions
- Implement the task
- Commit when done: `git add . && git commit -m "Goal 1: Data structuring complete"`

### You're Reviewing Progress
- Check `git log` for recent commits
- Review deliverables in `data/` and `docs/`
- Refer to `P6-PROTOTYPE-ROADMAP.md` for timeline

### You're Building on Previous Work
- Read the prompt file for your goal
- Refer to outputs from prior goals (in `data/` and `docs/`)
- Follow the same commit + notification pattern

---

## Key Metrics

**Success Criteria for Prototype:**
- Root-cause identification accuracy: **>85%**
- Dialogue turns: **<5 turns** (avg ~3)
- Time-to-resolution: **<3 minutes**
- Solution success rate: **>95%** (operator confirms fix works)

**Prototype Scope:** CP-AM-MAG only (3 errors, proof-of-concept)  
**Expansion:** Additional equipment systems (CP-F-BRANCH, CP-F-ASRS32) after prototype validation

---

## Questions?

Refer to the detailed prompt file for your goal. Each prompt includes:
- Full context
- Task definitions
- Implementation notes
- Success criteria
- Example outputs

---

**Created:** Feb 8, 2026  
**Project Owner:** Hal Zhou  
**Development Partner:** Wingman (Clawdbot)
