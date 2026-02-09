# P6 Dialogue Phases

Defines the 5-phase dialogue framework for CP-AM-MAG diagnostic conversations. Each phase has a clear purpose, agent role, entry/exit criteria, and expected inputs/outputs.

---

## Phase Overview

```
Phase 1       Phase 2          Phase 3          Phase 4            Phase 5
Greeting  -->  Observation  -->  Evidence     -->  Hypothesis     -->  Resolution
& Context      Collection       Gathering         Confirmation       & Verification
```

**Design Principles:**
- Each phase has a single responsibility (prevents jumping to conclusions)
- Entry/exit criteria create clear handoff points between phases
- The agent never proposes a fix without confirming the root cause first (Phase 4 before Phase 5)
- Target: entire dialogue completes in <5 turns

---

## Phase 1: Greeting & Context

**Purpose:** Establish context, set expectations, identify the equipment module.

**Agent Role:**
- Professional, calm tone (operator is stressed — production is down)
- Quick orientation (set expectation: "We'll have this sorted in a few questions")
- Gather basic info: which equipment module, general nature of the problem

**Entry Criteria:**
- Operator initiates contact (reports a problem or asks for help)

**Expected Input from Operator:**
- Equipment/module name (e.g., "CP-AM-MAG is down", "the magazine station")
- General complaint ("It stopped working", "I see an error", "line is stuck")
- Possibly: time symptoms started, recent actions

**Expected Output (agent captures):**
- Confirmed equipment module (CP-AM-MAG)
- General symptom category (error message, equipment halted, unusual behavior)
- Operator's experience level (inferred from language: technical terms vs. vague descriptions)

**Exit Criteria:**
- Equipment module identified
- General nature of problem understood
- Ready to ask about specific observations

**Typical Duration:** 1 turn (often merged with Phase 2 if operator provides enough detail upfront)

---

## Phase 2: Observation Collection

**Purpose:** Collect the operator's direct observations — what they see, hear, and experience.

**Agent Role:**
- Ask about HMI messages (request exact text)
- Ask about equipment state (halted, moving, sounds, lights)
- Document symptoms as reported (not interpretations)
- After collecting observations, invoke the Error Ranker (Goal 4) to identify candidate errors

**Entry Criteria:**
- Equipment module confirmed (from Phase 1)

**Expected Input from Operator:**
- HMI error message text (verbatim or paraphrased)
- Current equipment state ("completely stopped", "conveyor halted")
- Recent actions ("I just loaded parts", "it was running fine")
- Visual observations ("red banner on screen", "BG7 light is off")

**Expected Output (agent captures):**
- Clear symptom description
- Preliminary error candidate(s) identified via ranker
- Ranked list of possible errors with confidence scores

**Exit Criteria:**
- At least one error candidate identified with confidence > 0.5
- OR operator has provided enough detail to narrow candidates
- Ready to gather specific evidence for top candidate

**Typical Duration:** 1-2 turns

**Ranker Integration:**
- After the operator describes the problem, pass their description to `ErrorRanker.rank_errors()`
- If top candidate confidence > 0.7: proceed to Phase 3 with that error
- If top candidate confidence 0.5-0.7: ask one clarifying question, then proceed
- If all candidates < 0.5: ask for the exact HMI error message text

---

## Phase 3: Evidence Gathering

**Purpose:** Collect specific sensor data and physical evidence to narrow down the root cause within the top error candidate.

**Agent Role:**
- Ask for specific evidence items defined in the error's `diagnostic_steps`
- Guide operator to check specific locations (I/O module LEDs, physical state)
- Interpret evidence using the `variants` from Goal 1 data
- Determine which root cause the evidence points to

**Entry Criteria:**
- Top error candidate identified (from Phase 2)
- Error's `diagnostic_steps` loaded from structured data

**Expected Input from Operator:**
- Sensor LED status ("BG7 is off", "the light next to BG8 is on")
- Physical observations ("pallet is on the carrier", "no parts in the magazine")
- Confirmation of HMI message details

**Expected Output (agent captures):**
- Evidence collected for each diagnostic step
- Root cause hypothesis identified via `implies_root_cause` matching
- Sufficient evidence to confirm or refute the hypothesis

**Exit Criteria:**
- Evidence matches one of the `variants` in the diagnostic step
- Root cause hypothesis formed (linked to a specific `cause_id`)
- Ready to confirm with operator

**Typical Duration:** 1-2 turns

**Data-Driven Evidence Collection:**
The agent follows the `diagnostic_steps` from the matched error in `p6_errors_structured.jsonl`:
1. Step 1 (HMI confirmation) — may already be done in Phase 2
2. Step 2 (sensor/physical check) — ask operator to check the specific sensor LED
3. Match operator's response to a `variant.finding` to determine `implies_root_cause`

---

## Phase 4: Hypothesis Confirmation

**Purpose:** Confirm the root cause with the operator before proposing a fix.

**Agent Role:**
- Summarize findings clearly ("Based on what you've told me...")
- State the root cause hypothesis in plain language
- Ask operator to confirm or correct the interpretation
- If operator disagrees, loop back to Phase 3 for additional evidence

**Entry Criteria:**
- Evidence gathered (from Phase 3)
- Root cause hypothesis formed

**Expected Input from Operator:**
- Confirmation ("Yes, that sounds right", "That's it")
- Correction ("Actually, I do see a pallet there", "Wait, there are parts in the magazine")
- Additional detail that changes the interpretation

**Expected Output (agent captures):**
- Confirmed root cause (linked to specific `cause_id`)
- Clear understanding shared between agent and operator
- Ready to provide resolution steps

**Exit Criteria:**
- Operator confirms root cause interpretation
- OR operator provides correction and agent updates hypothesis (may loop back to Phase 3)
- Root cause confirmed → proceed to Phase 5

**Typical Duration:** 0-1 turns (often embedded in the same turn as Phase 3 response)

**Note:** For straightforward cases where evidence is unambiguous, Phase 4 can be combined with Phase 5 in a single agent turn: "Based on [evidence], it looks like [root cause]. Here's how to fix it: [steps]."

---

## Phase 5: Guided Resolution

**Purpose:** Lead operator through step-by-step fix and verify the problem is resolved.

**Agent Role:**
- Provide numbered, actionable resolution steps from the matched `resolutions[]` entry
- Steps are specific to the confirmed root cause (via `root_cause_ref`)
- Confirm each critical step completion
- Guide verification (how to know the fix worked)
- Close the dialogue

**Entry Criteria:**
- Root cause confirmed (from Phase 4)
- Matching resolution identified (via `root_cause_ref` in `resolutions[]`)

**Expected Input from Operator:**
- Step completion confirmations ("Done", "Pallet is loaded")
- Verification results ("Machine is running again", "Error cleared")
- Questions about specific steps ("Which way do the lugs face?")

**Expected Output:**
- Equipment functioning normally
- Error cleared from HMI
- Operator confident the fix worked

**Exit Criteria:**
- Operator confirms equipment is running
- OR operator confirms workaround applied (for sensor fault cases: Ignore pressed + lab manager report)
- Dialogue closed with positive confirmation

**Typical Duration:** 1 turn

**Resolution Path Selection:**
Based on the confirmed `cause_id`, the agent selects the matching resolution:
- If `cause_id` matches a physical problem (e.g., BG7-01) → provide physical fix steps
- If `cause_id` matches a sensor malfunction (e.g., BG7-02) → provide workaround + escalation steps

---

## Phase Transitions Summary

| From | To | Condition |
|------|----|-----------|
| Phase 1 | Phase 2 | Equipment module identified |
| Phase 2 | Phase 3 | Error candidate identified (confidence > 0.5) |
| Phase 2 | Phase 2 | All candidates low confidence → ask for HMI error text |
| Phase 3 | Phase 4 | Evidence collected, root cause hypothesis formed |
| Phase 3 | Phase 3 | Evidence ambiguous → ask additional questions |
| Phase 4 | Phase 5 | Operator confirms root cause |
| Phase 4 | Phase 3 | Operator corrects interpretation → gather more evidence |
| Phase 5 | Done | Operator confirms equipment running / workaround applied |

---

## Turn Budget

Target: <5 turns total. Typical distribution:

| Scenario | Ph1 | Ph2 | Ph3 | Ph4 | Ph5 | Total |
|----------|-----|-----|-----|-----|-----|-------|
| Clear case (operator provides error message) | 0* | 1 | 1 | 0** | 1 | 3 |
| Vague report (needs clarification) | 1 | 1 | 1 | 1 | 1 | 5 |
| Sensor fault (needs I/O check) | 0* | 1 | 1 | 1 | 1 | 4 |

\* Phase 1 often merged into Phase 2 (operator provides context in initial report)
\** Phase 4 often merged into Phase 5 (unambiguous evidence → skip separate confirmation)

---

*Last updated: Feb 8, 2026*
*Project: P6 Diagnostic Agent Prototype*
