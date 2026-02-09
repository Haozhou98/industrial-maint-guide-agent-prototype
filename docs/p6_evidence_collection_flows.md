# P6 Evidence Collection Flows

Question sequences, validation rules, and conflict handling for systematic evidence gathering across all 3 CP-AM-MAG errors.

---

## 1. Evidence Sequences

### CP-AM-MAG-001: "No Pallet Present"

#### Primary Sequence — Missing Pallet (3 turns)

**Turn 1: HMI Confirmation** (EV-001-01)
- Agent: "Can you read me the exact error message on the HMI screen?"
- Operator: "It says 'No pallet present! Check pallet/sensor BG7.'"
- Interpret: Confirmed CP-AM-MAG-001. Proceed to physical check.

**Turn 2: Physical + Sensor Check** (EV-001-02 + EV-001-03, combined)
- Agent: "Got it. Can you look at the carrier under the CP-AM-MAG — is there a pallet on it? And also check the BG7 LED on the I/O module — is it on or off?"
- Operator: "No pallet there, and BG7 is off."
- Interpret: Pallet absent + BG7 OFF = consistent. Root cause: BG7-01 (missing pallet). Confidence: 0.95.

**Turn 3: Resolution**
- Agent delivers fix steps. Operator loads pallet, presses Repeat.

**Evidence Summary:** HMI confirmed + pallet absent + BG7 OFF → Missing pallet (0.95 confidence, 3 turns)

---

#### Alternate Sequence — Sensor Malfunction (4 turns)

**Turn 1: HMI Confirmation** (EV-001-01)
- Agent: "Can you read me the exact error message on the HMI?"
- Operator: "No pallet present! Check pallet/sensor BG7."
- Interpret: Confirmed CP-AM-MAG-001.

**Turn 2: Physical Check** (EV-001-02)
- Agent: "Is there a pallet on the carrier?"
- Operator: "Yes, I loaded one. It's definitely there."
- Interpret: Pallet present — possible sensor issue. Need BG7 status.

**Turn 3: Sensor Check** (EV-001-03)
- Agent: "Can you check the BG7 LED on the I/O module — is it on or off?"
- Operator: "BG7 is off, but the pallet is right there."
- Interpret: Pallet present + BG7 OFF = sensor not detecting. Root cause: BG7-02 (sensor fault). Confidence: 0.90.

**Turn 4: Resolution**
- Agent delivers workaround: press Ignore, report sensor.

**Evidence Summary:** HMI confirmed + pallet present + BG7 OFF → Sensor malfunction (0.90 confidence, 4 turns)

---

#### Conflict Sequence — Ambiguous Seating (4 turns)

**Turn 1: HMI Confirmation** (EV-001-01)
- Same as above.

**Turn 2: Physical + Sensor Check** (EV-001-02 + EV-001-03)
- Agent: "Is there a pallet on the carrier? And is the BG7 LED on or off?"
- Operator: "I put a pallet on but BG7 is off."
- Interpret: Pallet reported present + BG7 OFF. Could be sensor fault OR improper seating.

**Turn 3: Clarification — Seating Check**
- Agent: "The sensor isn't detecting it. Can you check if the pallet is fully seated? Push it down into the carrier guides — it should click into place and feel flush."
- Operator: "Oh, it wasn't pushed down all the way. Let me... OK, it clicked in now."
- Interpret: Seating issue resolved. Check if BG7 responds.

**Turn 4: Verification**
- Agent: "Is the BG7 LED on now?"
- Operator: "Yes, BG7 turned on."
- Interpret: BG7 now detecting. Root cause was improper seating (BG7-01 variant). Press Repeat.

**Evidence Summary:** Pallet present but not seated → reseat → BG7 ON → resolved (0.85 confidence, 4 turns)

---

### CP-AM-MAG-002: "Front Cover Already Present"

#### Primary Sequence — Part on Pallet (3 turns)

**Turn 1: HMI Confirmation** (EV-002-01)
- Agent: "Can you read me the exact error message on the HMI?"
- Operator: "Front cover already present! Check workpiece/sensor BG8."
- Interpret: Confirmed CP-AM-MAG-002.

**Turn 2: Physical + Sensor Check** (EV-002-02 + EV-002-03, combined)
- Agent: "Is there a workpiece on the pallet? And is the BG8 LED on or off?"
- Operator: "Yes, there's a part on the pallet. BG8 is on."
- Interpret: Part present + BG8 ON = consistent. Root cause: BG8-01. Confidence: 0.95.

**Turn 3: Resolution**
- Agent: Remove part → confirm BG8 OFF → press Repeat.

**Evidence Summary:** HMI confirmed + part present + BG8 ON → Part present (0.95 confidence, 3 turns)

---

#### Alternate Sequence — Sensor False Positive (4 turns)

**Turn 1: HMI Confirmation** (EV-002-01)
- Agent: "Can you read me the exact error message?"
- Operator: "Front cover already present! Check workpiece/sensor BG8."
- Interpret: Confirmed CP-AM-MAG-002.

**Turn 2: Physical Check** (EV-002-02)
- Agent: "Is there a workpiece on the pallet?"
- Operator: "No, the pallet is completely clear."
- Interpret: No part visible — possible sensor false positive. Need BG8 status.

**Turn 3: Sensor Check** (EV-002-03)
- Agent: "Can you check the BG8 LED — is it on or off?"
- Operator: "BG8 is on, but there's nothing there."
- Interpret: No part + BG8 ON = sensor false positive. Root cause: BG8-02. Confidence: 0.90.

**Turn 4: Resolution**
- Agent: Press Ignore, report sensor to lab manager.

**Evidence Summary:** HMI confirmed + no part + BG8 ON → Sensor false positive (0.90 confidence, 4 turns)

---

#### Conflict Sequence — Partial Part (3 turns)

**Turn 1: HMI Confirmation** (EV-002-01)
- Same as above.

**Turn 2: Physical + Sensor Check** (EV-002-02 + EV-002-03)
- Agent: "Is there a workpiece on the pallet? And what's the BG8 LED status?"
- Operator: "There's a part kind of hanging off the edge, tilted. BG8 is on."
- Interpret: Part partially present + BG8 ON = part triggering sensor. Root cause: BG8-01. Confidence: 0.85.

**Turn 3: Resolution**
- Agent: Remove part completely → confirm BG8 OFF → press Repeat.

**Evidence Summary:** Partial part + BG8 ON → Part present (0.85 confidence, 3 turns)

---

### CP-AM-MAG-003: "Magazine is Empty"

#### Primary Sequence — Magazine Depleted (3 turns)

**Turn 1: HMI Confirmation** (EV-003-01)
- Agent: "Can you read me the exact error message on the HMI?"
- Operator: "Magazine is empty! Please refill or check sensor BG5."
- Interpret: Confirmed CP-AM-MAG-003.

**Turn 2: Physical + Sensor Check** (EV-003-02 + EV-003-03, combined)
- Agent: "Are there any workpieces in the magazine slots? And is the BG5 LED on or off?"
- Operator: "Magazine is completely empty. BG5 is off."
- Interpret: Magazine empty + BG5 OFF = consistent. Root cause: BG5-01. Confidence: 0.95.

**Turn 3: Resolution**
- Agent: Confirm part type with lab manager → refill → verify BG5 ON → press Repeat.

**Evidence Summary:** HMI confirmed + magazine empty + BG5 OFF → Magazine depleted (0.95 confidence, 3 turns)

---

#### Alternate Sequence — Sensor Malfunction (4 turns)

**Turn 1: HMI Confirmation** (EV-003-01)
- Agent: "Can you read me the exact error message?"
- Operator: "Magazine is empty! Please refill or check sensor BG5."
- Interpret: Confirmed CP-AM-MAG-003.

**Turn 2: Physical Check** (EV-003-02)
- Agent: "Are there workpieces loaded in the magazine?"
- Operator: "Yes, I just refilled it. There are parts in there."
- Interpret: Parts present — possible sensor issue. Need BG5 status.

**Turn 3: Sensor Check** (EV-003-03)
- Agent: "Can you check the BG5 LED — is it on or off?"
- Operator: "BG5 is off, even though the parts are right there."
- Interpret: Parts present + BG5 OFF = sensor not detecting. Root cause: BG5-02. Confidence: 0.90.

**Turn 4: Resolution**
- Agent: Press Ignore, report sensor to lab manager.

**Evidence Summary:** HMI confirmed + parts present + BG5 OFF → Sensor malfunction (0.90 confidence, 4 turns)

---

#### Conflict Sequence — Improper Part Seating (5 turns)

**Turn 1: HMI Confirmation** (EV-003-01)
- Same as above.

**Turn 2: Physical + Sensor Check** (EV-003-02 + EV-003-03)
- Agent: "Are there parts in the magazine? And is BG5 on or off?"
- Operator: "There are a few parts but they look jammed. BG5 is off."
- Interpret: Parts present but possibly not seated → BG5 not detecting.

**Turn 3: Clarification — Reload Parts**
- Agent: "The parts may not be seated properly for the sensor to detect them. Can you remove them and reload one by one, making sure each seats fully in its slot?"
- Operator: "OK... reloading them now."

**Turn 4: Verification**
- Agent: "Is BG5 on now?"
- Operator: "Yes, BG5 turned on."
- Interpret: Parts properly seated → BG5 detecting. Root cause resolved.

**Turn 5: Resolution**
- Agent: Press Repeat. Cycle resumes.

**Evidence Summary:** Parts jammed → reload → BG5 ON → resolved (0.80 confidence, 5 turns)

---

## 2. Evidence Validation Rules

### Confidence Thresholds

| Confidence | Interpretation | Action |
|------------|---------------|--------|
| >= 0.85 | High — root cause confirmed | Proceed to Phase 5 (Resolution) |
| 0.70 - 0.84 | Medium — likely root cause, minor ambiguity | Confirm with operator (Phase 4), then resolve |
| 0.50 - 0.69 | Low-medium — need more info | Ask 1-2 clarifying questions |
| < 0.50 | Low — insufficient evidence | Ask for HMI text if not yet provided; suggest lab manager if stuck |

### Confidence Calculation

Evidence confidence is cumulative across collected items:

```
base_confidence = 0.0

# HMI confirmation (EV-xxx-01)
if hmi_message_matches_known_error:
    base_confidence += 0.25

# Physical observation (EV-xxx-02)
base_confidence += physical_check.confidence_contribution  # 0.30-0.40

# Sensor LED check (EV-xxx-03)
base_confidence += sensor_check.confidence_contribution    # 0.20-0.30

# Consistency bonus
if physical_state and sensor_state are consistent:
    base_confidence += 0.10

# Cap at 0.95 (never 1.0 — always small uncertainty margin)
final_confidence = min(base_confidence, 0.95)
```

### Per-Error Decision Matrix

#### CP-AM-MAG-001: "No Pallet Present"

| Pallet State | BG7 LED | Root Cause | Confidence | Action |
|-------------|---------|------------|------------|--------|
| Absent | OFF | BG7-01 (missing) | 0.95 | Load pallet → Repeat |
| Present | OFF | BG7-02 (sensor) | 0.90 | Ignore → report sensor |
| Present (loose) | OFF | BG7-01 (seating) | 0.75 | Reseat pallet → check BG7 |
| Present | ON | Contradictory | 0.40 | Double-check, possible intermittent |
| Absent | ON | Contradictory | 0.30 | Unusual — escalate |

#### CP-AM-MAG-002: "Front Cover Already Present"

| Part State | BG8 LED | Root Cause | Confidence | Action |
|-----------|---------|------------|------------|--------|
| Present | ON | BG8-01 (part there) | 0.95 | Remove part → Repeat |
| Absent | ON | BG8-02 (sensor) | 0.90 | Ignore → report sensor |
| Partial | ON | BG8-01 (partial) | 0.85 | Remove part → Repeat |
| Absent | OFF | Contradictory | 0.40 | Try Repeat, possible transient |
| Present | OFF | Contradictory | 0.30 | Unusual — remove part anyway |

#### CP-AM-MAG-003: "Magazine is Empty"

| Magazine State | BG5 LED | Root Cause | Confidence | Action |
|---------------|---------|------------|------------|--------|
| Empty | OFF | BG5-01 (depleted) | 0.95 | Refill → verify BG5 ON → Repeat |
| Parts present | OFF | BG5-02 (sensor) | 0.90 | Ignore → report sensor |
| Jammed parts | OFF | BG5-01 (seating) | 0.75 | Reload properly → check BG5 |
| Parts present | ON | Contradictory | 0.40 | Reload + Repeat, possible transient |
| Empty | ON | Contradictory | 0.30 | Unusual — escalate |

---

## 3. Conflict Handling

### When Physical State and Sensor Disagree

**Pattern:** Operator reports one state, sensor indicates another.

**Agent approach:**
1. Acknowledge the conflict explicitly: "I see a mismatch between what you're describing and what the sensor shows."
2. Ask operator to verify the more easily checked item first (physical state).
3. If physical observation is strong and sensor disagrees → likely sensor issue.
4. If physical observation is uncertain → ask for closer inspection.

### Specific Conflict Scenarios

#### Conflict A: Pallet present but BG7 OFF
- Most common conflict for CP-AM-MAG-001
- Check 1: "Is the pallet fully seated into the carrier guides? Push it down firmly."
- Check 2: "Is anything blocking the sensor area underneath the pallet?"
- If pallet is seated and BG7 still OFF → sensor malfunction (BG7-02)
- If reseating fixes BG7 → seating issue (BG7-01 variant)

#### Conflict B: No part but BG8 ON
- Most common conflict for CP-AM-MAG-002
- Check 1: "Is the pallet completely clear? No debris, residue, or small fragments?"
- Check 2: "Has anything been placed near the sensor area recently?"
- If pallet is truly clear → sensor false positive (BG8-02)

#### Conflict C: Parts loaded but BG5 OFF
- Most common conflict for CP-AM-MAG-003
- Check 1: "Are the parts pushed all the way into the magazine slots?"
- Check 2: "Try removing one part and reinserting it firmly."
- If proper seating fixes BG5 → seating issue (BG5-01 variant)
- If BG5 stays OFF after proper seating → sensor malfunction (BG5-02)

### Escalation Rule

After 2 clarification attempts with no resolution:
- Agent: "I'm having difficulty pinpointing the exact issue remotely. I recommend contacting your lab manager to physically inspect the sensor. Please let them know: sensor [TAG] on CP-AM-MAG, base module CP-F."
- This prevents infinite loops and respects the operator's time.

---

## 4. Optimizations: Combining Evidence Checks

To stay within the <5 turn budget, the agent should combine evidence questions when possible:

**Single-turn combined check (recommended for experienced operators):**
"Can you check two things for me: (1) Is there a pallet on the carrier? And (2) is the BG7 LED on the I/O module on or off?"

**When to combine:**
- Operator has already confirmed the HMI error message
- Both checks are at the same physical location (carrier area + I/O module nearby)
- Operator seems technically comfortable

**When NOT to combine:**
- Operator is confused or unfamiliar with the equipment
- First interaction (keep it simple, one question at a time)
- Previous answer was unclear (need precise single-item response)

---

*Last updated: Feb 8, 2026*
*Project: P6 Diagnostic Agent Prototype*
