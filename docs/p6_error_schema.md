# P6 Error Schema Documentation

## 1. Overview

This schema defines a structured, machine-readable format for representing equipment errors in the CP-AM-MAG (Cyber-Physical Application Module Magazine) system. It converts raw error-solution documentation into JSONL records that enable:

- **LLM-based diagnostic reasoning**: Each record contains the full diagnostic pathway from symptom observation through evidence gathering to resolution.
- **Multi-path diagnosis**: Errors branch into different root causes based on evidence (e.g., physical problem vs. sensor malfunction), and each branch has its own resolution.
- **Agent dialogue planning**: Diagnostic steps map directly to questions an agent would ask an operator.

**Format**: JSONL (JSON Lines) — one valid JSON object per line, enabling streaming reads and independent record parsing.

---

## 2. Schema Definition

### Top-Level Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `error_id` | string | Yes | Unique identifier. Pattern: `CP-AM-MAG-NNN` |
| `error_name` | string | Yes | Human-readable error name as displayed on HMI |
| `system` | string | Yes | Equipment/module affected (e.g., `CP-AM-MAG`) |
| `pre_condition` | string | Yes | What must be true for the error to occur (system state, operator context) |
| `operator_observation` | string | Yes | What the operator sees/experiences when the error occurs |
| `root_causes` | array\<RootCause\> | Yes | Possible underlying causes, ordered by likelihood |
| `diagnostic_steps` | array\<DiagnosticStep\> | Yes | Sequential steps to gather evidence and narrow down the root cause |
| `resolutions` | array\<Resolution\> | Yes | Resolution procedures, one per root cause |

### RootCause Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `cause_id` | string | Yes | Unique ID within error. Pattern: `{sensor_tag}-NN` (e.g., `BG7-01`) |
| `description` | string | Yes | What is actually wrong |
| `likelihood` | string | Yes | One of: `high`, `medium`, `low` |

### DiagnosticStep Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `step` | integer | Yes | Step number (1-indexed, sequential) |
| `action` | string | Yes | What the operator/agent should do |
| `verification` | string | No | Expected result to confirm the step (used for confirmation steps) |
| `evidence_type` | string | Yes | Type of evidence: `hmi_message`, `io_status`, `visual_inspection` |
| `variants` | array\<Variant\> | No | Different possible findings at this step (present when step branches) |

### Variant Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `finding` | string | Yes | What the operator observes (e.g., "BG7 LED OFF, pallet present") |
| `interpretation` | string | Yes | What this finding means diagnostically |
| `implies_root_cause` | string | Yes | References a `cause_id` — which root cause this evidence points to |

### Resolution Object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `root_cause_ref` | string | Yes | References a `cause_id` — which root cause this resolution addresses |
| `root_cause` | string | Yes | Human-readable description of the confirmed root cause |
| `steps` | array\<string\> | Yes | Ordered, actionable steps the operator executes to resolve the issue |

---

## 3. Rationale

### Why JSONL?
- Each line is independently parseable — no need to load the full file
- Easy to append new errors without rewriting the file
- Compatible with streaming LLM training pipelines

### Why `resolutions` as an array (not singular)?
Each CP-AM-MAG error has two diagnostic branches:
1. **Physical problem** (e.g., missing pallet) — requires hands-on corrective action
2. **Sensor malfunction** (e.g., BG7 fault) — requires a temporary workaround (press Ignore) and escalation to the lab manager

Using an array of resolutions with `root_cause_ref` links each fix to the specific root cause identified during diagnosis. This enables the agent to select the correct resolution path based on evidence.

### Why `implies_root_cause` in variants?
Diagnostic step variants represent the branching point in diagnosis. The `implies_root_cause` field creates a direct link from evidence to root cause to resolution, enabling the agent to follow the chain:

```
diagnostic_steps[].variants[].implies_root_cause → root_causes[].cause_id → resolutions[].root_cause_ref
```

### Why `evidence_type`?
Different types of evidence require different collection methods:
- `hmi_message`: Operator reads text from HMI screen
- `io_status`: Operator checks physical LED status on I/O module
- `visual_inspection`: Operator visually examines equipment

This field helps the agent ask the right type of question.

---

## 4. Example

Full record for CP-AM-MAG-001 ("No pallet present."):

```json
{
  "error_id": "CP-AM-MAG-001",
  "error_name": "No pallet present.",
  "system": "CP-AM-MAG",
  "pre_condition": "A CP-F-LINEAR or CP-F-BRANCH equipped with a CP-AM-MAG. Phone case assembly orders are scheduled and started. A carrier has been transported by the conveyor and caught by a stopper in the CP-F base module.",
  "operator_observation": "The CP-AM-MAG halts and ceases to proceed to the programmed workpiece releasing process. The CP-F base module's HMI displays a red Interactive Error Message banner: 'No pallet present! Check pallet/sensor BG7.'",
  "root_causes": [
    {
      "cause_id": "BG7-01",
      "description": "The pallet has been removed from the carrier before being sent to the CP-AM-MAG.",
      "likelihood": "high"
    },
    {
      "cause_id": "BG7-02",
      "description": "BG7 sensor malfunction (fault, misalignment, or wiring issue) causing false-negative pallet detection.",
      "likelihood": "medium"
    }
  ],
  "diagnostic_steps": [
    {
      "step": 1,
      "action": "Confirm the fault on the CP-F base module HMI.",
      "verification": "The red Interactive Error Message banner displays: 'No pallet present! Check pallet/sensor BG7.'",
      "evidence_type": "hmi_message"
    },
    {
      "step": 2,
      "action": "Check the CP-AM-MAG I/O module LED for tag BG7.",
      "evidence_type": "io_status",
      "variants": [
        {
          "finding": "Pallet present but BG7 LED OFF",
          "interpretation": "False-negative pallet detection. Likely BG7 sensor fault, misalignment, or wiring issue.",
          "implies_root_cause": "BG7-02"
        },
        {
          "finding": "Pallet absent and BG7 LED OFF",
          "interpretation": "Consistent with a missing pallet. The sensor reading is correct.",
          "implies_root_cause": "BG7-01"
        }
      ]
    }
  ],
  "resolutions": [
    {
      "root_cause_ref": "BG7-01",
      "root_cause": "Missing pallet",
      "steps": [
        "Obtain an empty pallet without any workpiece. Ensure the two grasping lugs (pickup knobs) face upward to maintain compatibility with the ASRS pickup interface.",
        "Load and correctly orient the pallet on the carrier. Position the pallet so the edge closest to the grasping lugs faces outward (toward the accessible side of the carrier). Lower the pallet into the carrier's locating features and ensure the underside grooves fully engage with the carrier guides; correct seating is indicated by a positive seat/registration feel and a flush, stable fit.",
        "Press Repeat on the HMI.",
        "Verify the CP-AM-MAG module releases a workpiece onto the pallet. If successful, the 'No Pallet Present' fault is cleared and normal operation can resume."
      ]
    },
    {
      "root_cause_ref": "BG7-02",
      "root_cause": "BG7 sensor malfunction",
      "steps": [
        "Press Ignore on the HMI to proceed as a temporary workaround.",
        "Report to the lab manager with: (i) sensor tag: BG7, (ii) application module: CP-AM-MAG, (iii) base module: CP-F."
      ]
    }
  ]
}
```

---

## 5. Data Quality Checklist

Use this checklist to validate each error record:

- [x] Each error has a unique `error_id` following the `CP-AM-MAG-NNN` pattern
- [x] `root_causes` array has 2+ causes (to show branching diagnostic paths)
- [x] Each branching `diagnostic_step` has `variants` showing different evidence interpretations
- [x] Each variant has `implies_root_cause` referencing a valid `cause_id`
- [x] `resolutions` array has one entry per root cause
- [x] Each `resolutions[].root_cause_ref` matches a valid `cause_id`
- [x] Resolution steps are actionable (operator can execute them without additional information)
- [x] `pre_condition` clearly describes when the error can occur
- [x] `operator_observation` matches the actual HMI error message text (verified against source documentation)
- [x] `evidence_type` is one of the defined types (`hmi_message`, `io_status`, `visual_inspection`)
- [x] All `step` numbers are sequential starting from 1
- [x] JSONL is valid (each line parses independently with `jq`)

### Validation Command

```bash
# Verify each line is valid JSON
jq . data/p6_errors_structured.jsonl

# Count records (should be 3)
wc -l data/p6_errors_structured.jsonl

# Verify all error_ids are unique
jq -r '.error_id' data/p6_errors_structured.jsonl | sort -u | wc -l
```

---

## 6. Extending the Schema

When adding new errors (from other modules or additional CP-AM-MAG errors):

1. Assign the next sequential `error_id` (e.g., `CP-AM-MAG-004`)
2. For non-CP-AM-MAG modules, use the module prefix (e.g., `CP-F-LINEAR-001`)
3. Follow the same `root_causes` → `diagnostic_steps` → `resolutions` chain
4. Ensure every root cause has a corresponding resolution
5. Run the validation checklist above

---

*Schema version: 1.0*
*Last updated: Feb 8, 2026*
*Project: P6 Diagnostic Agent Prototype*
