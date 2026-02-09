# PROMPT-003: Dialogue Templates & Scaffolding
## Goal 3 — Define Structured Dialogue Phases, Agent Prompts, and Branching Logic

**Status:** Ready for execution  
**Dependencies:** Goal 1 (p6_errors_structured.jsonl)  
**Deliverables:** 3 files (see Expected Outcomes)

---

## Context

You've structured the 3 CP-AM-MAG errors (Goal 1). Now you need to define **how the agent engages the operator** to diagnose them. This goal creates dialogue templates—reusable patterns that guide conversation flow from initial observation through final resolution.

**Why Dialogue Templates?**
- Ensure consistent, professional tone
- Reduce hallucination (LLM stays within safe templates)
- Enable systematic evidence gathering
- Create reproducible diagnostic pathways

**Scope:**
- Define 5 dialogue phases (greeting → observation → evidence → hypothesis → resolution)
- Create LLM prompt templates for each phase
- Define branching conditions (how conversation adapts based on evidence)
- Write example end-to-end dialogues showing different paths

**What's OUT of Scope:**
- Implementing dialogue engine code (that's Goal 5)
- Integrating with LLM model training (that's later)
- Real-time conversation handling (that's Goal 6)

---

## Task Definition

### 1. Define Dialogue Phases

Create a 5-phase dialogue framework. Each phase has a purpose, agent role, and expected outcomes.

**Phase 1: Greeting & Context**
```
Purpose: Establish context, set expectations, get operator's system/module name

Agent Role: 
- Professional, calm tone (operator is stressed—system is down)
- Quick orientation (set expected dialogue length <5 turns)
- Gather basic info (equipment, time symptoms started)

Expected Input from Operator:
- Equipment/module name (e.g., "CP-AM-MAG is down")
- General complaint ("It stopped working", "I see an error")

Expected Output:
- Confirmed equipment module
- General symptom description
- Ready to move to observation collection
```

**Phase 2: Observation Collection**
```
Purpose: Get operator's direct observations (what they see/hear/experience)

Agent Role:
- Ask about HMI messages (specific text)
- Ask about sounds, vibrations, indicator lights
- Document exact symptoms (not interpretations)

Expected Input from Operator:
- HMI error message verbatim (or description)
- Current state of equipment
- Recent actions before error (what triggered it?)

Expected Output:
- Clear symptom description
- Preliminary error candidate(s) identified (via Goal 4 ranker)
- Ready to gather evidence to confirm/refute candidates
```

**Phase 3: Evidence Gathering**
```
Purpose: Collect sensor data, images, or other evidence to narrow down root cause

Agent Role:
- Ask for specific evidence items (sensor LED status, screenshots)
- Guide operator to check specific locations
- Interpret evidence (BG7 LED OFF = missing pallet OR sensor fault)

Expected Input from Operator:
- Sensor LED status ("BG7 is OFF", "BG8 is ON")
- Photos of error message, physical state
- Equipment location/status ("pallet is visible on carrier")

Expected Output:
- Root cause hypothesis confirmed
- Sufficient evidence to proceed to resolution
```

**Phase 4: Hypothesis Confirmation**
```
Purpose: Confirm root cause before proposing fix

Agent Role:
- Summarize findings
- State root cause hypothesis
- Ask operator to confirm interpretation

Expected Input from Operator:
- Confirmation ("Yes, that's it") or clarification ("Actually, the pallet is...")

Expected Output:
- Confirmed root cause
- Clear understanding of what's wrong
- Ready for resolution steps
```

**Phase 5: Guided Resolution**
```
Purpose: Lead operator through step-by-step fix

Agent Role:
- Provide numbered, actionable steps
- Confirm each step completion
- Guide verification (how to know it worked)

Expected Input from Operator:
- Confirmation of step completion ("Pallet loaded")
- Verification results ("Machine started working again")

Expected Output:
- Equipment functioning
- Operator confident in fix
- Dialogue closed
```

---

### 2. Create LLM Prompt Templates

For each phase, write a **system prompt template** and **example human utterances**. These templates will be fed to the LLM during real conversations.

**Template Structure:**

```markdown
## Phase [N]: [Phase Name]

### System Prompt (for LLM)
[Detailed instruction for LLM behavior in this phase]

### Example Agent Utterances
1. [Opening question]
2. [Follow-up if operator unclear]
3. [Confirmation]

### Example Operator Responses
1. [Typical response A]
2. [Typical response B - different path]
3. [Ambiguous/incomplete response]

### Branching Conditions
- IF operator provides [X], THEN [move to next phase]
- IF operator provides [Y], THEN [stay in current phase, ask for clarification]
```

**Full Example for Phase 2: Observation Collection**

```markdown
## Phase 2: Observation Collection

### System Prompt
You are a diagnostic assistant helping a factory operator troubleshoot equipment failure.
The operator has reported a problem with [SYSTEM_NAME]. Your goal is to understand what 
they directly observe—what they see on the HMI screen, how the equipment behaves, and when 
the problem started.

Ask about:
1. The exact error message shown on the HMI (request verbatim text or screenshot reference)
2. What the equipment is currently doing (halted, moving, sounds)
3. Any visual indicators (LED status, sensor lights)
4. When did this start? (Just now? After specific action?)

Keep your language simple and professional. Avoid technical jargon unless the operator 
uses it first. Be empathetic—they are likely stressed because production is down.

After 2-3 questions, you should have enough to move to Phase 3 (Evidence Gathering).

### Example Agent Utterances
1. "I can help you get this running again. Let's start with what you're seeing on the 
   CP-AM-MAG right now. Is there an error message on the HMI screen?"
2. "Can you read me the exact text of the error message? Or, if it's easier, can you 
   describe what it says?"
3. "And what's the equipment doing right now—is it completely stopped, or is something 
   still moving?"

### Example Operator Responses
- "Yes, there's a red banner that says 'No pallet present! Check pallet/sensor BG7.'"
- "It just stopped. I don't know what happened—it was working fine 5 minutes ago."
- "The magazine part is frozen. I can hear a beeping sound."

### Branching Conditions
- IF operator provides complete error message text → strong signal, move to Phase 3
- IF operator provides vague description ("something is wrong") → ask 1-2 follow-ups
- IF operator mentions specific recent action ("I just loaded...") → note timing, use for diagnosis
```

**You should create similar templates for all 5 phases.**

---

### 3. Define Branching Logic

Create a branching decision tree showing how the dialogue adapts based on evidence.

**For CP-AM-MAG Errors, Example Branching:**

```
Phase 2: Operator reports error message

├─ "No pallet present!" (error matches CP-AM-MAG-001)
│  └─ Phase 3: Ask about sensor status
│     ├─ "BG7 LED is OFF" + "I see a pallet on the carrier"
│     │  └─ Root Cause: BG7 sensor fault → Hypothesis phase → resolve with "Report sensor"
│     ├─ "BG7 LED is OFF" + "No pallet on carrier"
│     │  └─ Root Cause: Missing pallet → Hypothesis phase → resolve with "Load pallet"
│     └─ "BG7 LED is ON"
│        └─ Clarify: "Sensor shows pallet present, but error says absent. Double-check..."
│
├─ "Front cover already present!" (error matches CP-AM-MAG-002)
│  └─ Phase 3: Ask about sensor status
│     ├─ "BG8 LED is ON" + "I see a part on the pallet"
│     │  └─ Root Cause: Old part not removed → Hypothesis phase → resolve with "Remove part"
│     ├─ "BG8 LED is ON" + "No part visible"
│     │  └─ Root Cause: BG8 sensor false positive → Hypothesis phase → resolve with "Report sensor"
│     └─ "BG8 LED is OFF"
│        └─ Clarify: "Sensor shows no part, but error says part present. Check physically..."
│
└─ "Magazine is empty!" (error matches CP-AM-MAG-003)
   └─ Phase 3: Ask about sensor status
      ├─ "BG5 LED is OFF" + "Parts visible in magazine"
      │  └─ Root Cause: BG5 sensor malfunction → Hypothesis phase → resolve with "Report sensor"
      ├─ "BG5 LED is OFF" + "Magazine is empty"
      │  └─ Root Cause: Magazine depleted → Hypothesis phase → resolve with "Refill magazine"
      └─ "BG5 LED is ON"
         └─ Clarify: "Sensor shows parts present. Why does system think magazine is empty?"
```

---

### 4. Write Example End-to-End Dialogues

Create 6 complete example dialogues showing different paths through the dialogue tree.

**Requirements:**
- Each dialogue should be 3-5 turns (goal is <5 turns per spec)
- Show different root causes
- Show branching (one dialogue where operator provides clear info, one where they need clarification)
- Document turn count and root cause identified

**Format:**

```markdown
### Dialogue Example 1: "No Pallet Present" - Clear Case

**Root Cause:** Missing pallet  
**Turn Count:** 3  
**Path:** Observation → Evidence (pallet missing) → Hypothesis → Resolution

**Turn 1 - Agent:**
"I can help. What error are you seeing on the CP-AM-MAG?"

**Turn 1 - Operator:**
"There's a red banner saying 'No pallet present! Check pallet/sensor BG7.'"

**Turn 2 - Agent:**
"Thanks. Looking at the carrier now—do you see a pallet on it?"

**Turn 2 - Operator:**
"No, it's completely empty. I thought I loaded one, but it's gone."

**Turn 3 - Agent:**
"I think I found it. You're missing the pallet. Let me guide you through loading a new one:
1. Get an empty pallet with upward-facing grasping lugs
2. Position it on the carrier with the lugs facing up and outward
3. Make sure it seats fully into the carrier's guides
4. When ready, press 'Repeat' on the HMI

Try this and let me know when it's loaded."

**Turn 3 - Operator:**
"Done. Machine is running again. It worked!"

**Result:** ✅ Root cause confirmed (missing pallet). Problem resolved in 3 turns.
```

Create 6 dialogues total, covering:
1. No pallet present (missing pallet) — clear case
2. No pallet present (sensor malfunction) — needs clarification
3. Front cover already present (old part) — clear case
4. Front cover already present (sensor false positive) — needs clarification
5. Magazine empty (actually empty) — clear case
6. Magazine empty (sensor malfunction) — needs clarification

---

## Expected Outcomes

### Deliverable 1: `p6_dialogue_phases.md`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/docs/p6_dialogue_phases.md`
- Content: 5 phases with purpose, role, expected inputs/outputs
- Audience: Developers building dialogue engine

### Deliverable 2: `p6_dialogue_prompts.md`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/docs/p6_dialogue_prompts.md`
- Content: LLM system prompts for each phase + example utterances
- Format: Ready to copy into LLM system prompt field
- Sections: One per phase (5 total)

### Deliverable 3: `p6_dialogue_branching_and_examples.md`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/docs/p6_dialogue_branching_and_examples.md`
- Content: Branching decision tree + 6 complete example dialogues
- Purpose: Show real conversation flows for agent validation

---

## Implementation Notes

### Key Design Decisions

1. **5 Phases, Not Fewer**
   - Some systems use 3 phases. We use 5 to ensure clear branching:
   - Phase 1 (Greeting) establishes trust and context
   - Phase 2 (Observation) collects raw symptoms
   - Phase 3 (Evidence) narrows down root cause
   - Phase 4 (Hypothesis) confirms understanding
   - Phase 5 (Resolution) executes fix
   
   This structure prevents jumping to conclusions (common LLM pitfall).

2. **Templates Are Guardrails**
   - Templates keep LLM within safe bounds
   - Each phase has ~3 example utterances (not exhaustive)
   - LLM should follow structure, but can vary language naturally
   - Example: Agent can say "What error message do you see?" OR "Read me the error message if you can"
   
3. **Branching is Data-Driven**
   - Branching logic is based on sensor states (BG5, BG7, BG8)
   - This is deterministic, not probabilistic
   - Enables consistent diagnosis across different operators

4. **Example Dialogues Are Training Data**
   - These 6 examples will inform future LLM fine-tuning
   - They show expected behavior patterns
   - They demonstrate turn-count targets (<5 turns)

### Referencing Goal 1 Data

Your templates should reference the structured error data from Goal 1:

```python
# Pseudo-code for how Goal 3 feeds into Goal 4+5
error_data = load_jsonl("data/p6_errors_structured.jsonl")
# error_data[0] = {error_id, error_name, root_causes, diagnostic_steps, ...}

# In Phase 2, when operator says "No pallet present":
matching_error = find_error_by_name(error_data, "No pallet present")
# Now we know what diagnostic_steps to ask about (from error_data)
```

---

## Success Criteria

✅ **Complete & Comprehensive**
- [ ] All 5 phases defined with clear purpose and outcomes
- [ ] Each phase has system prompt + example utterances
- [ ] Branching tree covers all 3 errors (CP-AM-MAG-001, 002, 003)
- [ ] 6 example dialogues included (2 per error)

✅ **Practical & Realistic**
- [ ] Example utterances sound natural (not robotic)
- [ ] Branching conditions match real sensor states
- [ ] Turn counts are <5 (goal is 3-4)
- [ ] Dialogues show different operator communication styles

✅ **Well-Connected to Goal 1**
- [ ] Branching logic references error_id and diagnostic_steps from Goal 1
- [ ] Error names in examples match Goal 1 data exactly
- [ ] Evidence requirements align with Goal 1 root_causes

---

## Questions Before Starting

- Should we include timeout handling? (e.g., "If operator doesn't respond in 30s...")
- Should Phase 5 (Resolution) include verification steps, or is "operator confirms it works" sufficient?
- Do we need different tone variants (formal vs. friendly)?

---

## Next Steps (After This Goal)

Once deliverables are validated:
1. Commit: `git add . && git commit -m "Goal 3: Dialogue templates and branching logic complete"`
2. Hand off to Goal 4 (Ranking & Error Matching)

---

**Last Updated:** Feb 8, 2026  
**Author:** Wingman  
**Project:** P6 Diagnostic Agent Prototype
