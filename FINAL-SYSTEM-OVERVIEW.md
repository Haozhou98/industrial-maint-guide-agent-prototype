# Final System Overview: P6 Diagnostic Agent Prototype

**Date:** Feb 8, 2026  
**Status:** All prompt files complete and ready for Claude Code execution  
**Target Completion:** End of week 3 (Feb 21, 2026)

---

## What You'll Have When Complete

A **working interactive troubleshooting agent** that:

1. ✅ **Runs locally** on your PC with a small LLM (GPT-2, Llama, Mistral)
2. ✅ **Guides operators** through equipment diagnosis step-by-step
3. ✅ **Identifies root causes** with >85% accuracy
4. ✅ **Completes diagnosis** in <5 dialogue turns
5. ✅ **Provides resolution** with clear, numbered steps
6. ✅ **Verifies the fix** works before closing dialogue

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  INTERACTIVE AGENT SESSION                  │
│                                                               │
│  You (Operator): "The conveyor stopped. HMI shows error."   │
│                          ↓                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ DiagnosticAgent (Goal 6)                             │   │
│  │ ├─ Manages conversation flow (5 phases)              │   │
│  │ ├─ Tracks what we know (ConversationState)           │   │
│  │ └─ Orchestrates all components below                 │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Phase 2: Observation Collection                      │   │
│  │ ├─ You describe the error                            │   │
│  │ └─ ErrorRanker (Goal 4) identifies top candidates   │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Phase 3: Evidence Gathering                          │   │
│  │ ├─ Agent asks about sensor states                    │   │
│  │ ├─ Evidence Requirements (Goal 5) guide questions    │   │
│  │ └─ Validation logic (Goal 5) checks sufficiency      │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Phase 4: Hypothesis Confirmation                     │   │
│  │ └─ Agent summarizes findings & confirms root cause   │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Phase 5: Guided Resolution                           │   │
│  │ ├─ Agent provides step-by-step fix (from Goal 1)    │   │
│  │ └─ You execute steps, confirm it works              │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                    │
│  You: "Done! Machine is working again!"                      │
│                          ↓                                    │
│  Agent: "Perfect. Diagnosed in 4 turns, 95% confidence."     │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Flow: How All Goals Connect

### Goal 1: Data Structuring
```
Input: /Users/thewingman-hz/Desktop/CP-AM-MAG/error-solution-pairs-complete-doc.md
↓
Output: data/p6_errors_structured.jsonl
{
  "error_id": "CP-AM-MAG-001",
  "error_name": "No pallet present",
  "root_causes": [
    {"cause_id": "BG7-01", "description": "Pallet has been removed"},
    {"cause_id": "BG7-02", "description": "BG7 sensor malfunction"}
  ],
  "diagnostic_steps": [
    {"step": 1, "action": "Confirm error on HMI"},
    {"step": 2, "action": "Check BG7 LED status", "variants": [...]}
  ],
  "resolution": {
    "steps": [
      "Obtain empty pallet with grasping lugs facing upward",
      "Load pallet on carrier with correct orientation",
      ...
    ]
  }
}
```

### Goal 3: Dialogue Templates
```
Input: data/p6_errors_structured.jsonl (from Goal 1)
↓
Defines: 5 phases × dialogue prompts for LLM
├─ Phase 1 (Greeting): "Hello, I'm here to help..."
├─ Phase 2 (Observation): "Can you describe what you see?"
├─ Phase 3 (Evidence): "Let me ask about sensor status..."
├─ Phase 4 (Hypothesis): "So the issue is..."
└─ Phase 5 (Resolution): "Here's how to fix it:..."
↓
Output: docs/p6_dialogue_phases.md, p6_dialogue_prompts.md
```

### Goal 4: Ranking & Error Matching
```
Input: data/p6_errors_structured.jsonl (from Goal 1)
↓
Operator Input: "Error says 'No pallet present' and BG7 sensor is off"
↓
ErrorRanker:
1. Extract keywords: ["pallet", "error", "BG7"]
2. Score each error:
   - CP-AM-MAG-001 ("No pallet"): 95 points ← TOP MATCH
   - CP-AM-MAG-002: 15 points
   - CP-AM-MAG-003: 10 points
3. Return: [RankingResult(error_id="CP-AM-MAG-001", confidence=0.95)]
↓
Output: src/error_ranker.py (ErrorRanker class)
```

### Goal 5: Evidence Collection
```
Input: data/p6_errors_structured.jsonl (from Goal 1)
↓
Defines: What evidence to collect per error
├─ Mandatory: HMI message, sensor status, physical state
├─ Optional: Additional verification checks
└─ Validation: When is evidence "sufficient"? (>0.85 confidence)
↓
Example: For "No pallet present"
  Question 1: "Read me the error message"
  Question 2: "Is BG7 LED ON or OFF?"
  Question 3: "Is pallet visible on carrier?"
  → If all 3 consistent: confidence = 0.95 → move to resolution
↓
Output: data/p6_evidence_requirements.json, docs/p6_evidence_collection_flows.md
```

### Goal 6: Integration & Testing
```
Input: All outputs from Goals 1-5
↓
Assembles into:
├─ DiagnosticAgent class (orchestrator)
├─ ConversationState class (tracks dialogue state)
└─ DiagnosticAgentTester class (evaluates performance)
↓
Main Loop:
  Turn 1: Agent greets, starts Phase 1
  Turn 2: You describe problem
  Turn 3: Ranker identifies error candidates
  Turn 4: Agent asks evidence questions (Phase 3)
  Turn 5: Evidence validator checks confidence
  Turn 6: Agent confirms root cause (Phase 4)
  Turn 7: Agent provides resolution steps (Phase 5)
  Turn 8: You confirm fix works
  Turn 9: Agent provides summary & closes dialogue
↓
Output: src/diagnostic_agent.py, src/conversation_state.py, 
        tests/test_e2e_scenarios.py
```

---

## Example Interaction: "No Pallet Present" Error

```
═══════════════════════════════════════════════════════════════════
                    P6 DIAGNOSTIC AGENT
═══════════════════════════════════════════════════════════════════

[AGENT - PHASE 1]:
"Hello! I'm here to help troubleshoot your CP-AM-MAG module. 
I understand something stopped working. Let's figure out what's wrong 
and get you back up and running quickly."

[YOU]:
"The conveyor is blocked and the HMI displays: 'No pallet present! 
Check pallet/sensor BG7.'"

[AGENT - PHASE 2]:
*Analyzing your input...*
*Identified top candidate: "No pallet present" (95% confidence)*

"Got it. That message tells me a lot. Now let me ask a quick question 
to narrow this down:

When you look at the CP-AM-MAG I/O module, check the LED labeled 'BG7'. 
Is it ON (glowing) or OFF (dark)?"

[YOU]:
"BG7 LED is OFF."

[AGENT - PHASE 3]:
*Confidence increasing: 0.95 × 0.95 = 0.90*

"Okay, good to know. Now one more thing: Look at the carrier under 
the CP-AM-MAG module. Is there a pallet sitting on it right now?"

[YOU]:
"No, the carrier is empty. The pallet is gone."

[AGENT - PHASE 3]:
*All evidence collected. Confidence: 0.95*
*Evidence validation: ALL CLEAR FOR ROOT CAUSE*

*Moving to Phase 4...*

"Perfect. I have a clear picture now. Here's what's happening:

ROOT CAUSE IDENTIFIED: Missing pallet
- HMI correctly reports no pallet
- BG7 sensor correctly shows it's OFF (not detecting anything)
- Physically, the carrier is empty

Is this consistent with what you're seeing?"

[YOU]:
"Yes, that's exactly it. Someone must have taken the pallet."

[AGENT - PHASE 4]:
"Excellent. We're on the same page. Now let me walk you through 
how to fix this:"

[AGENT - PHASE 5]:
"Here are the steps to get the CP-AM-MAG running again:

1. Obtain an empty pallet with upward-facing grasping lugs 
   (the pickup knobs on top)

2. Load the pallet onto the carrier:
   - Position it so the edge closest to the grasping lugs faces outward
   - Lower it into the carrier's locating features
   - Ensure the underside grooves fully engage with the guides
   - You'll feel a positive "seat" and it should sit flush

3. Once the pallet is seated, come back to the HMI and press 'Repeat'

4. The CP-AM-MAG should now release a workpiece onto the pallet

Let me know when you've completed these steps and if it works."

[YOU]:
"Okay, I'm getting a new pallet from storage. Loading it now...
Got it positioned correctly. Pressing Repeat on the HMI now...

YES! The machine just released a workpiece onto the pallet! 
It's working again!"

[AGENT - PHASE 5]:
"Perfect! That's exactly what should happen.

═══════════════════════════════════════════════════════════════════
                      DIAGNOSIS COMPLETE
═══════════════════════════════════════════════════════════════════

Summary:
- Equipment: CP-AM-MAG
- Error Diagnosed: "No pallet present"
- Root Cause: Missing pallet (high confidence, 0.95)
- Dialogue Turns: 7
- Time to Resolution: ~3 minutes
- Status: ✅ FIXED

The fix was straightforward—the pallet had been removed from 
the carrier. Loading a new pallet and pressing Repeat resolved 
the issue immediately.

Thank you for working through this with me. If you see similar 
errors in the future, follow this same diagnostic path.
═══════════════════════════════════════════════════════════════════"
```

---

## How to Run the Agent When Complete

```bash
# 1. Navigate to project
cd /Users/thewingman-hz/projects/p6-diagnostic-agent

# 2. Start the interactive agent
python -m src.interactive_agent

# 3. Agent greets you
# 4. You type your problem description
# 5. Agent guides you through diagnosis and resolution
# 6. Full transcript and results saved to logs/

# Optional: Run test suite
pytest tests/test_e2e_scenarios.py -v

# Results:
# SCENARIO-001-A (No Pallet - Clear Case) ... PASS ✅
# SCENARIO-001-B (No Pallet - Sensor Fault) ... PASS ✅
# SCENARIO-002-A (Front Cover Present) ... PASS ✅
# SCENARIO-003-A (Magazine Empty) ... PASS ✅
# 
# Summary: 4/4 tests passed (100%)
# Average accuracy: 95%
# Average turns: 3.8
```

---

## Timeline: What Gets Built When

```
WEEK 1 (Feb 1-7):
  ✅ Goal 1: Data Structuring → p6_errors_structured.jsonl
  ✅ Setup Goals 3-4 prompts

WEEK 1-2 (Feb 8-14):
  → Goal 3: Dialogue Templates (Claude Code)
     Output: 5 phases, dialogue prompts, branching logic
  
  → Goal 4: Ranking & Matching (Claude Code, parallel)
     Output: error_ranker.py, matching tests

WEEK 2 (Feb 15-21):
  → Goal 5: Evidence Collection (Claude Code)
     Output: evidence requirements, question sequences
  
  → Goal 6: Integration & Testing (Claude Code)
     Output: diagnostic_agent.py, conversation state, test suite
  
  → Testing & Validation
     Run 6-9 test scenarios, measure accuracy, turns, time
     Debug any issues, polish dialogue

WEEK 3 (Feb 22-28):
  → Final Polish & Documentation
  → Ready for operator use
```

---

## Key Design Principles

### 1. Knowledge-Driven, Not Just LLM-Driven
- LLM handles **dialogue phrasing** (natural, conversational)
- Knowledge base handles **logic** (what to ask, when, how to decide)
- Result: Small LLM + structured knowledge = reliable agent

### 2. Constrained Prompting
```
Instead of: "Help the user troubleshoot their equipment problem"
We do:      "You are in Phase 3 (Evidence Gathering).
             Ask specifically about the BG7 LED status.
             Keep to one question."
```

### 3. Evidence-Based Diagnosis
- Don't jump to conclusions
- Ask for specific, verifiable evidence
- Validate evidence sufficiency before moving forward

### 4. Operator-Centric
- Use simple language (no jargon)
- Ask specific questions (not "what's wrong?")
- Provide clear, numbered steps for resolution
- Confirm fix works before closing

---

## Success Metrics (Target)

| Metric | Target | Why It Matters |
|--------|--------|----------------|
| Root-cause accuracy | >85% | Diagnosis is correct |
| Dialogue turns | <5 avg | Operator's time is valuable |
| Time to resolution | <3 min | Quick problem-solving |
| Solution success rate | >95% | Fixes actually work |
| Operator confidence | Qualitative | User trusts the agent |

---

## What Happens After Prototype Validation

Once Goals 1-6 are complete and tested:

1. **Expand to Other Modules**
   - Add CP-F-LINEAR errors
   - Add CP-F-BRANCH errors
   - Add CP-F-ASRS32 errors
   - NOW revisit Goal 2 (Error Taxonomy) for multi-system organization

2. **Improve Accuracy**
   - Collect operator feedback on dialogue clarity
   - Fine-tune LLM prompts
   - Add new error scenarios

3. **Production Deployment**
   - Integrate with actual HMI systems
   - Real-time sensor data integration
   - Logging and analytics

---

## Project Files Overview

```
p6-diagnostic-agent/
├── README.md                                    [Project overview]
├── P6-PROTOTYPE-ROADMAP.md                      [Goals breakdown]
├── RATIONALE-GOAL-2-SKIPPED.md                  [Why skip taxonomy]
├── FINAL-SYSTEM-OVERVIEW.md                     [This file]
│
├── PROMPT-001-DATA-STRUCTURING.md               [Goal 1 ✅ Done]
├── PROMPT-003-DIALOGUE-TEMPLATES.md             [Goal 3 📋 Ready]
├── PROMPT-004-RANKING-AND-MATCHING.md           [Goal 4 📋 Ready]
├── PROMPT-005-EVIDENCE-COLLECTION.md            [Goal 5 📋 Ready]
├── PROMPT-006-INTEGRATION-AND-TESTING.md        [Goal 6 📋 Ready]
│
├── data/
│   ├── p6_errors_structured.jsonl               [Goal 1 output - stand-alone]
│   ├── p6_evidence_requirements.json             [Goal 5 output - to build]
│   └── README.md
│
├── docs/
│   ├── p6_dialogue_phases.md                     [Goal 3 output]
│   ├── p6_dialogue_prompts.md                    [Goal 3 output]
│   ├── p6_dialogue_branching_and_examples.md     [Goal 3 output]
│   ├── p6_evidence_collection_flows.md           [Goal 5 output]
│   └── README.md
│
├── src/
│   ├── error_ranker.py                          [Goal 4 output]
│   ├── diagnostic_agent.py                      [Goal 6 output]
│   ├── conversation_state.py                    [Goal 6 output]
│   └── __init__.py
│
├── tests/
│   ├── test_ranking.py                          [Goal 4 output]
│   ├── test_e2e_scenarios.py                    [Goal 6 output]
│   └── README.md
│
└── .git/                                        [Version control]
```

---

## Ready to Execute

All prompt files are complete and in the project folder. When you're ready to have Claude Code build these:

1. **Send Goal 3 Prompt** (`PROMPT-003-DIALOGUE-TEMPLATES.md`)
2. **Send Goal 4 Prompt** (`PROMPT-004-RANKING-AND-MATCHING.md`)  
   *(can be parallel)*
3. **Wait for completion**, review outputs
4. **Send Goal 5 Prompt** (`PROMPT-005-EVIDENCE-COLLECTION.md`)
5. **Send Goal 6 Prompt** (`PROMPT-006-INTEGRATION-AND-TESTING.md`)
6. **Test the agent** with test scenarios
7. **You play operator**, get troubleshooting guidance

---

**Status:** Ready for Claude Code  
**All files:** Committed to git  
**Next step:** Start Goal 3

