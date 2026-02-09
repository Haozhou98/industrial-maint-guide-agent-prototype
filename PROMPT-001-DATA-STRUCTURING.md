# PROMPT-001: Data Structuring & Formatting
## Goal 1 — Convert Raw CP-AM-MAG Data to Structured Training Format

**Status:** Ready for execution 
**Deliverables:** 3 files (see Expected Outcomes)

---

## Context

You're building a prototype diagnostic agent for equipment maintenance. The first step is converting raw error-solution documentation into structured data format suitable for LLM training and agent reasoning.

**Source Material:**
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/source_material`
- Files:
  - `error-solution-pairs-complete-doc.md` — 3 error definitions with step-by-step solutions
  - `images/` directory — HMI screenshots and I/O status photos

**Errors to Process:**
1. "No pallet present." (BG7 sensor)
2. "Front cover already present!" (BG8 sensor)
3. "Magazine is empty!" (BG5 sensor)

---

## Task Definition

### 1. Define Error Schema (JSONL Structure)

Create a structured schema for representing errors in JSONL format. Each record should capture:

**Core Fields:**
```json
{
  "error_id": "CP-AM-MAG-001",
  "error_name": "No pallet present",
  "system": "CP-AM-MAG",
  "pre_condition": "...",
  "operator_observation": "HMI displays error message",
  "root_causes": [
    {
      "cause_id": "BG7-01",
      "description": "Pallet has been removed from carrier",
      "likelihood": "high"
    },
    {
      "cause_id": "BG7-02", 
      "description": "BG7 sensor malfunction",
      "likelihood": "medium"
    }
  ],
  "diagnostic_steps": [
    {
      "step": 1,
      "action": "Confirm error on HMI",
      "verification": "Red banner shows: 'No pallet present! Check pallet/sensor BG7.'"
    },
    {
      "step": 2,
      "action": "Check BG7 LED status",
      "evidence_type": "io_status",
      "variants": [
        {
          "finding": "BG7 LED OFF (pallet present)",
          "interpretation": "False-negative detection (sensor fault)"
        },
        {
          "finding": "BG7 LED OFF (pallet absent)",
          "interpretation": "Consistent with missing pallet"
        }
      ]
    }
  ],
  "resolution": {
    "root_cause": "Missing pallet",
    "steps": [
      "Obtain empty pallet with upward-facing grasping lugs",
      "Load pallet on carrier with correct orientation",
      "Press Repeat on HMI",
      "Verify workpiece release"
    ]
  }
}
```

**Field Definitions:**
- `error_id`: Unique identifier (e.g., CP-AM-MAG-001, CP-AM-MAG-002, CP-AM-MAG-003)
- `error_name`: Human-readable error name
- `system`: Equipment/module affected
- `pre_condition`: What must be true for error to occur
- `operator_observation`: What operator sees/experiences
- `root_causes`: Array of possible underlying causes (with likelihood)
- `diagnostic_steps`: Sequential steps to gather evidence and narrow down cause
  - Each step has: action, verification method, possible findings
  - Finding variants show how to interpret evidence
- `resolution`: For confirmed root cause, how to fix it

---

### 2. Convert 3 CP-AM-MAG Errors to Structured Format

Read `error-solution-pairs-complete-doc.md` and convert each of the 3 errors into the schema above.

**Mapping Guide:**
- "Error Description" → `operator_observation` + `pre_condition`
- "Possible Root Cause" list → `root_causes` array
- "Fixing" steps 1-2 → `diagnostic_steps` (evidence gathering)
- "Fixing" steps 3-5 → `resolution` (action to fix)

**Output:** `p6_errors_structured.jsonl`
- One JSON object per line
- 3 lines total (one per error)
- Valid JSON (can be parsed individually)

---

### 3. Create Dialogue Variation Examples

For each of the 3 errors, create 3-5 realistic dialogue variations showing different operator symptom descriptions and diagnostic pathways.

**Variation Scenarios:**

**Error 1: "No pallet present"**
- Variation 1A: Operator reports error message; pallet actually missing
- Variation 1B: Operator reports error; pallet present but sensor misaligned
- Variation 1C: Operator confused (thinks pallet is loaded)

**Error 2: "Front cover already present"**
- Variation 2A: Operator reports error; old part was not removed
- Variation 2B: Operator reports error; sensor giving false positive
- Variation 2C: Part is partially present (not fully seated)

**Error 3: "Magazine is empty"**
- Variation 3A: Operator reports error; magazine genuinely out of stock
- Variation 3B: Operator reports error; parts are there but sensor failed
- Variation 3C: Parts loaded but not seated correctly in magazine

**Format:** `p6_dialogue_examples.md`

Each variation should have:
1. **Operator Initial Report** (what they say/observe)
2. **Diagnostic Path** (which questions agent should ask)
3. **Root Cause** (what was actually wrong)
4. **Resolution** (what operator did to fix it)
5. **Dialogue Turn Count** (how many exchanges needed)

Example structure:
```markdown
### Error 1: "No pallet present"

#### Variation 1A: Missing Pallet (Straightforward)
**Operator Initial Report:**
"The magazine line isn't moving. I see a red error on the CP-AM-MAG screen."

**Agent's Likely Questions:**
1. "Can you read me the exact error message?"
2. "Can you describe what's on the carrier right now?"
3. "Is there a pallet loaded on the carrier?"

**Root Cause:** Missing pallet (BG7 sensor correctly OFF, no pallet present)

**Resolution:** Operator fetches pallet, loads it, presses Repeat

**Dialogue Turns:** 3

#### Variation 1B: Sensor Misalignment
**Operator Initial Report:**
"Magazine error again. I know I loaded a pallet, but the machine won't move."

... (similar structure)
```

---

### 4. Create Error Schema Documentation

Document the schema design in `p6_error_schema.md`:

**Sections:**
1. **Overview** — Why this schema (what problem it solves)
2. **Schema Definition** — JSON structure with field descriptions
3. **Rationale** — Design choices (why these fields? how do they enable diagnosis?)
4. **Example** — One full error record (pretty-printed)
5. **Data Quality Checklist** — How to validate entries

**Example Data Quality Checklist:**
- [ ] Each error has unique error_id
- [ ] root_causes array has 2+ causes (to show branching)
- [ ] Each diagnostic_step has "variants" showing different evidence interpretations
- [ ] resolution.steps are actionable (operator can execute them)
- [ ] pre_condition is clear (when does this error occur?)
- [ ] operator_observation matches what they see on HMI (verified against screenshots)

---

## Expected Outcomes

### Deliverable 1: `p6_errors_structured.jsonl`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/data/p6_errors_structured.jsonl`
- Content: 3 JSON objects (one per line), each representing a CP-AM-MAG error
- Format: Valid JSONL (each line is valid JSON; can parse independently)
- Validation: Run `jq . data/p6_errors_structured.jsonl` to verify (should parse cleanly)

### Deliverable 2: `p6_error_schema.md`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/docs/p6_error_schema.md`
- Content: Complete schema documentation (see Section 4 above)
- Audience: Future developers; should enable them to extend schema

### Deliverable 3: `p6_dialogue_examples.md`
- Location: `/Users/thewingman-hz/projects/p6-diagnostic-agent/docs/p6_dialogue_examples.md`
- Content: 3-5 realistic dialogue variations per error (9-15 scenarios total)
- Purpose: Demonstrate diagnostic pathways for future goal planning

---

## Implementation Notes

### Processing the Source Document

1. **Read** `/Users/thewingman-hz/projects/p6-diagnostic-agent/source_material/error-solution-pairs-complete-doc.md`
2. **Extract** key information per error:
   - Error name, description, pre-conditions
   - Possible root causes (listed with likelihood assessment)
   - Step-by-step fixing procedure
3. **Map** to schema fields
   - Group fixing steps into diagnostic_steps (evidence gathering) vs. resolution (fix actions)
   - Create "variants" for diagnostic steps (show different evidence outcomes)

### Handling Ambiguity

Some steps in the source doc are conditional (e.g., "if BG7 LED is OFF, then..."). These are **diagnostic_steps with variants**.

Example:
```json
{
  "step": 2,
  "action": "Check BG7 LED status on I/O module",
  "evidence_type": "io_status",
  "variants": [
    {
      "finding": "BG7 LED ON (pallet present)",
      "interpretation": "..."
    },
    {
      "finding": "BG7 LED OFF (pallet absent)",
      "interpretation": "..."
    }
  ]
}
```

### Creating Dialogue Variations

The variations should reflect real operator behavior:
- Some operators will describe the error message verbatim
- Some will describe their observation (e.g., "line stopped")
- Some will mix up details or be unsure
- The diagnostic path branches based on their responses

---

## Success Criteria

✅ **Complete & Correct**
- [ ] All 3 errors converted to schema
- [ ] No required fields missing
- [ ] JSON is valid (tested with jq)

✅ **Realistic**
- [ ] root_causes match source document
- [ ] diagnostic_steps match procedures in source
- [ ] dialogue_examples reflect realistic operator behavior

✅ **Well-Documented**
- [ ] p6_error_schema.md explains all fields
- [ ] Data quality checklist is provided
- [ ] Dialogue examples show decision branching

---

## Questions to Ask Before Starting

- Is the schema structure clear?
- Should we include additional metadata (e.g., error severity, typical resolution time)?
- Should dialogue examples be in JSON format for future automation, or is Markdown sufficient for now?

---

## Next Steps (After This Goal)

Once deliverables are validated:
1. Commit to git: `git add . && git commit -m "Goal 1: Data structuring complete"`
2. Return to Wingman with message: "Goal 1 complete. Ready for Goal 2 (Error Taxonomy)."

---

**Last Updated:** Feb 8, 2026  
**Author:** Wingman and Haozhou 
**Project:** P6 Diagnostic Agent Prototype
