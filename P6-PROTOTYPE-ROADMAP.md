# P6 Prototype Development Roadmap

## Overall Vision

Build an interactive diagnostic agent for equipment maintenance support. Starting with CP-AM-MAG (3 error-solution pairs) as proof-of-concept.

**Success Criteria:**
- >85% correct root-cause identification
- <5 dialogue turns
- <3 minutes to resolution
- >95% solution success rate

---

## Major Goals → Sub-Goals Decomposition

### **GOAL 1: Data Structuring & Formatting** ✅ ACTIVE (Week 1)

**Purpose:** Convert raw CP-AM-MAG documentation into structured, machine-readable format suitable for training and agent reasoning.

**Scope:**
- Input: `error-solution-pairs-complete-doc.md` + HMI/IO screenshots
- Output: `p6_errors_structured.jsonl` + `p6_error_schema.md`
- What's IN: Error definitions, symptoms, root causes, diagnostic evidence, resolution steps
- What's OUT: Agent logic, dialogue generation, ranking algorithms (later goals)

**Sub-tasks:**
1. Define unified error schema (JSONL structure)
2. Convert 3 CP-AM-MAG errors to structured format
3. Create 3-5 example dialogue variations per error
4. Validate data quality + document schema

**Expected Outcomes:**
- `p6_errors_structured.jsonl` — 9-15 training examples (3 errors × 3-5 variations)
- `p6_error_schema.md` — Schema documentation with examples
- Checklist of data quality standards (validated)

**Boundaries:**
- No dialogue generation logic yet (raw variations only)
- No ranking algorithm (that's Goal 3)
- Focused on CP-AM-MAG only (proof-of-concept)

---

### **GOAL 2: Error Taxonomy & Classification** (Week 2)

**Purpose:** Define structured taxonomy of errors, symptoms, and diagnostic pathways to enable systematic classification.

**Scope:**
- Define error hierarchy (category → type → variant)
- Map symptoms to errors (symptom signatures)
- Define evidence requirements per error (what questions to ask)
- Create diagnostic decision tree

**Expected Outcomes:**
- `p6_error_taxonomy.md` — Hierarchical error definitions
- `p6_symptom_signatures.json` — Symptoms mapped to errors
- `p6_diagnostic_trees.md` — Decision paths for each error

**Boundaries:**
- Taxonomy is descriptive only (no code logic)
- Focused on what operators observe (symptoms), not internal implementation

---

### **GOAL 3: Dialogue Templates & Scaffolding** (Week 2-3)

**Purpose:** Build dialogue patterns (observation → questions → hypothesis → resolution) that guide interactive diagnosis.

**Scope:**
- Define dialogue phases (greeting, observation collection, evidence gathering, hypothesis, resolution)
- Create prompt templates for agent utterances
- Define branching logic (how conversation adapts based on evidence)

**Expected Outcomes:**
- `p6_dialogue_templates.md` — Phase-based dialogue structure
- `p6_prompt_templates.json` — LLM prompts for each dialogue phase
- Example dialogue transcripts (manually written)

**Boundaries:**
- Template-based (not learning-based initially)
- Manual examples only (no training data generation yet)

---

### **GOAL 4: Ranking & Error Matching** (Week 3-4)

**Purpose:** Implement matching algorithm to rank candidate errors given operator's initial symptom description.

**Scope:**
- Parse operator's initial description (symptom extraction)
- Rank errors by relevance (similarity metrics)
- Return top-N candidates with confidence scores

**Expected Outcomes:**
- `error_ranker.py` — Matching/ranking algorithm
- `test_ranking.py` — Test cases with real operator descriptions
- Ranking accuracy metrics

**Boundaries:**
- Ranking only (no dialogue yet)
- Can use simple similarity (keyword matching, fuzzy string, or embedding-based)
- Tested on 3 errors only

---

### **GOAL 5: Evidence Collection & Flow** (Week 4)

**Purpose:** Define what evidence is needed for each error and how agent systematically collects it.

**Scope:**
- Evidence requirements per error (HMI screenshot, I/O status, sensor readings, etc.)
- Question sequences (what to ask in what order)
- Evidence validation (check if evidence is sufficient)

**Expected Outcomes:**
- `p6_evidence_requirements.json` — Evidence checklist per error
- `evidence_collector.py` — Logic to guide evidence gathering
- Example evidence collection flows

**Boundaries:**
- No vision/image processing (agent describes, operator verifies)
- Evidence collection is sequential and deterministic

---

### **GOAL 6: End-to-End Integration & Testing** (Week 4-5)

**Purpose:** Assemble all components into working agent; test on sample operator queries.

**Scope:**
- Integrate ranker + dialogue templates + evidence collector
- Build agent orchestration logic
- Create test scenarios with real operator descriptions
- Measure: dialogue turns, time-to-resolution, success rate

**Expected Outcomes:**
- `diagnostic_agent.py` — Main agent orchestrator
- `test_e2e_scenarios.py` — End-to-end test cases
- Metrics report (accuracy, turns, time)

---

## Timeline

| Week | Goals | Deliverables |
|------|-------|--------------|
| 1 | **Goal 1** (Data Structuring) | `p6_errors_structured.jsonl`, `p6_error_schema.md` |
| 1-2 | **Goal 3** (Dialogue Templates) | `p6_dialogue_phases.md`, `p6_dialogue_prompts.md`, examples |
| 2 | **Goal 4** (Ranking & Matching) | `error_ranker.py`, `test_ranking.py` |
| 2-3 | **Goal 5** (Evidence Collection) | `p6_evidence_requirements.json`, `evidence_collector.py` |
| 3 | **Goal 6** (Integration & Testing) | `diagnostic_agent.py`, test report |

**Note:** Goal 2 (Error Taxonomy) deferred to post-prototype expansion. See `RATIONALE-GOAL-2-SKIPPED.md`

---

## How to Proceed

### Now (Goal 1)
1. Read `PROMPT-001-DATA-STRUCTURING.md`
2. Execute in Claude Code
3. Validate outputs
4. Return to Wingman when complete

---

*Updated Feb 8, 2026*
