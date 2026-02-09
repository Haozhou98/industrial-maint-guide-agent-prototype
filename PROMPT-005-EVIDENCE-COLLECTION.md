# PROMPT-005: Evidence Collection & Flow
## Goal 5 — Define What Evidence Is Needed and How Agent Systematically Collects It

**Status:** Ready for specification  
**Estimated Duration:** 2-3 hours  
**Dependencies:** Goal 1 (error data), Goal 3 (dialogue phases), Goal 4 (ranking)  
**Deliverables:** 2 files (see Expected Outcomes)

---

## Context

After the agent ranks candidate errors (Goal 4), it needs to **systematically gather evidence** to confirm the root cause. Goal 5 defines:
1. What evidence is required per error
2. What questions to ask, in what order
3. How to validate if evidence is sufficient
4. How to handle conflicting or ambiguous evidence

**Why Evidence Collection?**
- Prevents jumping to conclusions (many symptoms look similar initially)
- Enables confident root-cause identification (>85% accuracy target)
- Provides operator confidence that diagnosis is thorough
- Shortens dialogue by asking only relevant questions (<5 turns)

**Scope:**
- Define evidence requirements per error
- Map to diagnostic_steps from Goal 1
- Create question sequences (what to ask, how to ask)
- Handle evidence variants (conflicting findings, edge cases)
- Create evidence validation logic (when is evidence "sufficient"?)

**What's OUT of Scope:**
- LLM prompt engineering (that's Goal 6)
- Image/sensor data processing (out of prototype scope)
- Real-time data integration (manual operator responses only)

---

## Task Definition

### 1. Define Evidence Requirements Per Error

For each CP-AM-MAG error, specify what evidence must be collected to reach confident diagnosis.

**Structure:**

```json
{
  "error_id": "CP-AM-MAG-001",
  "error_name": "No pallet present",
  "evidence_requirements": [
    {
      "evidence_id": "EV-001-01",
      "name": "HMI Error Message Confirmation",
      "type": "text_observation",
      "criticality": "mandatory",
      "question": "Can you read me the exact error message shown on the HMI?",
      "expected_findings": [
        "Red banner: 'No pallet present! Check pallet/sensor BG7.'"
      ],
      "interpretation": "Confirms this is the pallet-present error, not another error"
    },
    {
      "evidence_id": "EV-001-02",
      "name": "Sensor Status Check (BG7 LED)",
      "type": "io_status",
      "criticality": "mandatory",
      "question": "Check the CP-AM-MAG I/O module. What's the status of the BG7 LED (is it ON or OFF)?",
      "expected_findings": [
        "BG7 LED is OFF",
        "BG7 LED is ON (unexpected)"
      ],
      "interpretation_variants": [
        {
          "finding": "BG7 LED is OFF",
          "next_step": "Proceed to physical pallet check (EV-001-03)"
        },
        {
          "finding": "BG7 LED is ON",
          "next_step": "Pallet detected by sensor. Ask operator to double-check physical state."
        }
      ]
    },
    {
      "evidence_id": "EV-001-03",
      "name": "Physical Pallet Presence Check",
      "type": "physical_observation",
      "criticality": "mandatory",
      "question": "Look at the carrier under the CP-AM-MAG. Is there a pallet sitting on it right now?",
      "expected_findings": [
        "Yes, pallet is visible",
        "No, pallet is missing",
        "Unclear / partially visible"
      ],
      "interpretation_variants": [
        {
          "finding": "Yes, pallet is visible",
          "root_cause": "BG7 sensor malfunction (false negative)",
          "confidence": "high"
        },
        {
          "finding": "No, pallet is missing",
          "root_cause": "Missing pallet",
          "confidence": "high"
        },
        {
          "finding": "Unclear",
          "next_step": "Ask operator to take closer look or describe what they see"
        }
      ]
    }
  ],
  "evidence_sufficiency": {
    "minimum_mandatory": ["EV-001-01", "EV-001-02", "EV-001-03"],
    "decision_tree": "If (HMI = 'No pallet') AND (sensor_status + physical_state consistent) → SUFFICIENT"
  }
}
```

**Key Concepts:**

- **Evidence Type:** text_observation, io_status, physical_observation, sensor_reading
- **Criticality:** mandatory (must collect) vs. optional (helps, but not required)
- **Interpretation Variants:** Shows how different findings point to different root causes
- **Next Step:** Based on finding, what to ask next (branching logic)

---

### 2. Create Question Sequences

Map evidence requirements to **natural, dialogue-friendly question sequences**. These will be fed to the LLM in Goal 6.

**Format:**

```markdown
## Evidence Sequence for CP-AM-MAG-001: "No Pallet Present"

### Primary Sequence (High Confidence Path)

**Turn 1: HMI Confirmation**
- Agent asks: "Can you read me the exact error message on the HMI screen?"
- Operator responds with: "No pallet present! Check pallet/sensor BG7."
- Agent interprets: ✅ Confirms error type

**Turn 2: Sensor Status**
- Agent asks: "Now check the CP-AM-MAG I/O module. Look for the LED labeled 'BG7'. Is it ON or OFF?"
- Operator responds with: "The BG7 LED is OFF."
- Agent interprets: ✅ Sensor not detecting pallet

**Turn 3: Physical Pallet Check**
- Agent asks: "Looking at the carrier under the module, is there a pallet on it right now?"
- Operator responds with: "No, the carrier is empty."
- Agent interprets: ✅ Root cause confirmed = Missing pallet

**Root Cause Identified:** Missing pallet (high confidence, 3 consistent data points)
**Confidence Score:** 0.95+
**Diagnostic Turns:** 3
**Ready for:** Resolution (move to Phase 5 in dialogue)

---

### Alternate Sequence (Ambiguous Path)

**Turn 1: HMI Confirmation**
- Same as primary

**Turn 2: Sensor Status**
- Operator responds: "The BG7 LED is OFF."
- Agent interprets: ✅ Sensor not detecting

**Turn 3: Physical Pallet Check**
- Operator responds: "Actually, yes, there IS a pallet on the carrier. I can see it."
- Agent interprets: ⚠️ CONFLICT: Sensor says OFF (no pallet), but operator sees pallet present

**Clarification Turn (Turn 4):**
- Agent asks: "I'm seeing a conflict. The sensor shows no pallet, but you see one. Can you check:
  1. Is the pallet fully seated into the carrier's guides? (Or is it resting on top?)
  2. Does the pallet look aligned with the sensor?
  3. Any obstructions between the pallet and sensor?"
- Operator responds: "Ah, the pallet is just resting on top—not fully seated."
- Agent interprets: ⚠️ Root cause = Incorrect seating OR sensor blocked

**Root Cause Identified:** Pallet misaligned or sensor blocked (medium confidence, needs operator verification)
**Confidence Score:** 0.70-0.80
**Diagnostic Turns:** 4
**Ready for:** Resolution with sensor inspection step
```

**Create similar sequences for other 2 errors.**

---

### 3. Define Evidence Validation Logic

Create decision rules that determine when evidence is "sufficient" to move to diagnosis/resolution.

**Validation Rules:**

```
## For CP-AM-MAG-001: "No Pallet Present"

RULE_1: "High Confidence Diagnosis"
├─ IF HMI message mentions "pallet" 
│  AND BG7 sensor status is clear (ON or OFF)
│  AND Physical pallet state is confirmed
│  THEN confidence = 0.95, ready for resolution

RULE_2: "Medium Confidence with Clarification Needed"
├─ IF HMI message is clear
│  AND BG7 sensor status = OFF
│  AND Physical state = pallet visible but misaligned
│  THEN confidence = 0.75, ask 1 clarification question

RULE_3: "Low Confidence - Need More Info"
├─ IF HMI message is unclear
│  OR BG7 sensor status is ambiguous ("flickering"?)
│  OR Physical state is unclear
│  THEN confidence < 0.50, ask follow-up question about [specific aspect]

RULE_4: "Insufficient Evidence - Suggest Inspection"
├─ IF After 2 clarification attempts, still ambiguous
│  THEN confidence = 0.40, suggest: "Let me connect you with the lab manager to inspect the sensor closely."
```

**Thresholds:**
- Confidence ≥ 0.85 → Move to Phase 5 (Resolution)
- Confidence 0.70-0.85 → Move to Phase 4 with additional sensor inspection step
- Confidence < 0.70 → Ask 1-2 clarifying questions before moving forward

---

### 4. Handle Evidence Conflicts

Define how agent handles **contradictory evidence**.

**Example Scenario:**

```
Operator says:
  - "HMI shows 'No pallet present'"
  - "But I can see a pallet on the carrier"
  - "BG7 LED is OFF"

Conflict Analysis:
  └─ Physical pallet present
  └─ But sensor (BG7) doesn't detect it
  └─ Interpretation: Sensor malfunction OR pallet misaligned

Agent Response:
  "I see a potential issue. The pallet is there, but the sensor doesn't detect it.
  This usually means:
  1. The pallet isn't fully seated (sensor can't see underneath)
  2. The sensor is blocked or misaligned
  3. The sensor has failed
  
  Let's check: Is the pallet fully inserted into the carrier's locating grooves?
  Or does it feel loose/wobbly?"
```

**Create conflict handling guidelines for all error combinations.**

---

## Expected Outcomes

### Deliverable 1: `p6_evidence_requirements.json`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/data/p6_evidence_requirements.json`
- Content: Structured evidence requirements for all 3 errors
- Format: JSON (one error object per section)
- Structure: (see Task Definition Section 1)
- Total size: ~200-300 lines (comprehensive but focused)

**Example entry structure:**
```json
{
  "error_id": "CP-AM-MAG-001",
  "evidence_requirements": [
    { evidence objects with all fields }
  ],
  "evidence_sufficiency": { decision rules }
}
```

### Deliverable 2: `docs/p6_evidence_collection_flows.md`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/docs/p6_evidence_collection_flows.md`
- Content: Question sequences + validation logic + conflict handling
- Sections:
  1. Evidence Sequences (3 errors × 2-3 paths each = 6-9 sequences)
  2. Evidence Validation Rules (decision thresholds per error)
  3. Conflict Handling (what to do when evidence contradicts)
- Audience: LLM prompting + debugging dialogue flows

---

## Implementation Notes

### Mapping to Goal 1 Data

Evidence requirements should directly reference diagnostic_steps from Goal 1:

```python
# Goal 1 provided:
goal1_error = {
  "error_id": "CP-AM-MAG-001",
  "diagnostic_steps": [
    {
      "step": 1,
      "action": "Confirm error on HMI",
      "verification": "Red banner shows..."
    },
    {
      "step": 2,
      "action": "Check BG7 LED status",
      "evidence_type": "io_status",
      "variants": [...]
    },
    # ... more steps
  ]
}

# Goal 5 uses this to create evidence requirements:
goal5_evidence = {
  "evidence_id": "EV-001-02",
  "name": "Sensor Status Check (BG7 LED)",
  "maps_to_goal1_step": 2,
  "question": "What's the status of the BG7 LED?",
  # ... (based on diagnostic_steps from Goal 1)
}
```

### Dialogue Turn Counting

Each evidence question = 1 dialogue turn. Target: <5 turns total

```
Primary sequence example:
  Turn 1: Confirm HMI error message
  Turn 2: Check sensor status
  Turn 3: Physical pallet check
  Turn 4: (Optional clarification if needed)
  Turn 5: (Final confirmation before resolution)
  
Goal: Moves to Phase 5 (Resolution) by turn 3-4 latest
```

### Question Phrasing for Non-Technical Operators

Questions should be:
- ✅ Simple language (avoid jargon unless operator used it first)
- ✅ Action-oriented ("Look at...", "Check...", "Read me...")
- ✅ Specific (not "What do you see?" but "Is the BG7 LED ON or OFF?")
- ✅ Constraining (yes/no or multiple choice when possible)

---

## Success Criteria

✅ **Complete & Consistent**
- [ ] All 3 errors have evidence requirements defined
- [ ] Each error has 3-4 mandatory evidence items
- [ ] Evidence requirements map to Goal 1 diagnostic_steps
- [ ] Question sequences are natural and specific

✅ **Practical for Dialogue**
- [ ] Questions are phrased for non-technical operators
- [ ] Validation rules enable confident diagnosis (<5 turns)
- [ ] Conflict handling is clear and non-confusing
- [ ] Sequences show both "happy path" and "alternative path"

✅ **Well-Connected to Other Goals**
- [ ] References Goal 1 diagnostic_steps (not just duplicating)
- [ ] Uses error_id and error_name from Goal 1
- [ ] Feeds into Goal 6 dialogue orchestration
- [ ] Confidence thresholds support <5 turn target

---

## Questions Before Drafting

- Should we include estimated time-to-collect-evidence per path?
- For conflicting evidence, should we suggest operator escalation to lab manager earlier?
- Should evidence validation include a "confidence percentage" that updates with each piece of evidence?

---

## Next Steps (After This Goal)

Once deliverables are validated:
1. Commit: `git add . && git commit -m "Goal 5: Evidence collection flows and validation logic"`
2. Use as reference for Goal 6 (dialogue orchestration)
3. Goal 6 will consume this data to guide conversation flow

---

**Last Updated:** Feb 8, 2026  
**Author:** Wingman  
**Project:** P6 Diagnostic Agent Prototype
