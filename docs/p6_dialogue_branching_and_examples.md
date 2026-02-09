# P6 Dialogue Branching Logic & Example Dialogues

Branching decision tree for all 3 CP-AM-MAG errors, plus 6 complete end-to-end example dialogues demonstrating different diagnostic paths.

---

## Branching Decision Tree

### Top-Level: Error Identification (Phase 2)

```
Operator reports problem
│
├─ Operator provides exact HMI error message
│  ├─ Contains "No pallet present" ──────────► CP-AM-MAG-001 (confidence: high)
│  ├─ Contains "Front cover already present" ► CP-AM-MAG-002 (confidence: high)
│  └─ Contains "Magazine is empty" ──────────► CP-AM-MAG-003 (confidence: high)
│
├─ Operator provides partial/paraphrased message
│  ├─ Mentions "pallet" ────────────────────► CP-AM-MAG-001 (confidence: medium)
│  ├─ Mentions "cover" or "part already" ───► CP-AM-MAG-002 (confidence: medium)
│  ├─ Mentions "empty" or "refill" ─────────► CP-AM-MAG-003 (confidence: medium)
│  └─ Ask: "Can you read the exact error text on the HMI?"
│
├─ Operator mentions sensor tag
│  ├─ "BG7" ────────────────────────────────► CP-AM-MAG-001 (confidence: high)
│  ├─ "BG8" ────────────────────────────────► CP-AM-MAG-002 (confidence: high)
│  └─ "BG5" ────────────────────────────────► CP-AM-MAG-003 (confidence: high)
│
└─ Operator provides only vague description
   └─ Ask: "Is there an error message on the HMI screen? Can you read it to me?"
```

### Error-Specific: Root Cause Determination (Phase 3)

#### CP-AM-MAG-001: "No pallet present." (Sensor BG7)

```
Evidence: Check pallet presence + BG7 LED
│
├─ Pallet ABSENT + BG7 LED OFF
│  └─ Root Cause: BG7-01 (Missing pallet)
│     └─ Resolution: Load pallet → Press Repeat
│
├─ Pallet PRESENT + BG7 LED OFF
│  └─ Root Cause: BG7-02 (Sensor malfunction)
│     └─ Resolution: Press Ignore → Report to lab manager
│
├─ Pallet PRESENT + BG7 LED ON
│  └─ Contradictory: Sensor sees pallet, but error triggered
│     └─ Ask operator to recheck. Possible intermittent fault or pallet seating issue.
│        └─ If pallet was not fully seated: reseat → BG7 should turn ON → Press Repeat
│
└─ Pallet ABSENT + BG7 LED ON
   └─ Contradictory: Sensor sees pallet but none is there
      └─ Unusual. Ask operator to double-check both observations.
```

#### CP-AM-MAG-002: "Front cover already present!" (Sensor BG8)

```
Evidence: Check workpiece presence + BG8 LED
│
├─ Workpiece PRESENT + BG8 LED ON
│  └─ Root Cause: BG8-01 (Part present on pallet)
│     └─ Resolution: Remove workpiece → Confirm BG8 OFF → Press Repeat
│
├─ No workpiece + BG8 LED ON
│  └─ Root Cause: BG8-02 (Sensor false positive)
│     └─ Resolution: Press Ignore → Report to lab manager
│
├─ No workpiece + BG8 LED OFF
│  └─ Contradictory: Sensor sees no part, but error triggered
│     └─ Ask operator to recheck. Error may have been transient.
│        └─ Try pressing Repeat to see if error clears
│
└─ Workpiece PRESENT + BG8 LED OFF
   └─ Contradictory: Part is there but sensor doesn't see it
      └─ Unusual. Remove part anyway, then Press Repeat.
```

#### CP-AM-MAG-003: "Magazine is empty!" (Sensor BG5)

```
Evidence: Check magazine contents + BG5 LED
│
├─ Magazine EMPTY + BG5 LED OFF
│  └─ Root Cause: BG5-01 (Magazine depleted)
│     └─ Resolution: Refill magazine → Confirm BG5 ON → Press Repeat
│
├─ Parts PRESENT + BG5 LED OFF
│  └─ Root Cause: BG5-02 (Sensor malfunction)
│     └─ Resolution: Press Ignore → Report to lab manager
│        └─ Also: check if parts are properly seated in slots
│
├─ Parts PRESENT + BG5 LED ON
│  └─ Contradictory: Sensor sees parts, but error triggered
│     └─ Ask operator to recheck. Parts may not be seated correctly.
│        └─ Remove and reload parts → Check BG5 → Press Repeat
│
└─ Magazine EMPTY + BG5 LED ON
   └─ Contradictory: Sensor sees parts but magazine is empty
      └─ Unusual. Sensor contamination possible. Press Ignore → Report.
```

---

## Complete Example Dialogues

### Dialogue 1: "No Pallet Present" — Clear Case (Missing Pallet)

**Error:** CP-AM-MAG-001
**Root Cause:** BG7-01 (Missing pallet)
**Turn Count:** 3
**Path:** Observation → Evidence → Resolution

---

**Turn 1 — Operator:**
"The magazine line stopped. There's a red error on the CP-AM-MAG screen that says 'No pallet present! Check pallet/sensor BG7.'"

**Turn 1 — Agent:**
"That's the missing-pallet error. Let me help you check — can you look at the carrier under the CP-AM-MAG? Is there a pallet sitting on it?"

*(Phase 2 complete: error identified as CP-AM-MAG-001. Moving to Phase 3.)*

---

**Turn 2 — Operator:**
"No, the carrier is empty. There's no pallet on it."

**Turn 2 — Agent:**
"That confirms it — the pallet is missing, which is why the machine stopped. Here's what to do:
1. Get an empty pallet — make sure the two grasping lugs (small knobs) face **upward**
2. Place it on the carrier with the lug edge facing **outward** (toward you)
3. Push it down until it clicks flush into the carrier guides
4. Press **Repeat** on the HMI

Let me know once you've done that."

*(Phase 3 evidence: pallet absent. Phase 4 confirmation embedded. Phase 5 resolution delivered.)*

---

**Turn 3 — Operator:**
"Done. Loaded the pallet, pressed Repeat. Machine released a workpiece and it's running again."

**Turn 3 — Agent:**
"That's it — you're all set. The error is cleared. Let me know if anything else comes up."

**Result:** Root cause confirmed (missing pallet). Resolved in 3 turns.

---

### Dialogue 2: "No Pallet Present" — Needs Clarification (Sensor Malfunction)

**Error:** CP-AM-MAG-001
**Root Cause:** BG7-02 (Sensor malfunction)
**Turn Count:** 4
**Path:** Observation → Evidence (2 questions) → Hypothesis → Resolution

---

**Turn 1 — Operator:**
"I loaded a pallet but the CP-AM-MAG still says no pallet present. This keeps happening."

**Turn 1 — Agent:**
"I understand — let's figure out why it's not detecting the pallet. Can you confirm the HMI says 'No pallet present! Check pallet/sensor BG7'?"

*(Phase 2: error likely CP-AM-MAG-001 based on description. Confirming.)*

---

**Turn 2 — Operator:**
"Yes, that's exactly what it says. And the pallet is definitely there — I just loaded it."

**Turn 2 — Agent:**
"Good, so the pallet is present but the machine doesn't see it. Can you check the I/O module on the CP-AM-MAG — look for the LED labeled BG7. Is it lit or not?"

*(Phase 3: collecting sensor evidence to determine root cause.)*

---

**Turn 3 — Operator:**
"BG7 light is off, but the pallet is right there on the carrier."

**Turn 3 — Agent:**
"That confirms it — this is a sensor issue. The pallet is present but BG7 isn't detecting it, which means the sensor is likely misaligned or has a wiring problem. Here's the workaround:
1. Press **Ignore** on the HMI to let the machine continue
2. Report to your lab manager: sensor **BG7** on **CP-AM-MAG**, base module **CP-F**

They'll need to look at the sensor. Go ahead and press Ignore."

*(Phase 3 evidence: pallet present + BG7 OFF = sensor fault (BG7-02). Phase 4 + 5 combined.)*

---

**Turn 4 — Operator:**
"Pressed Ignore, machine is moving again. I'll tell the lab manager about BG7."

**Turn 4 — Agent:**
"You're all set. The machine will run normally for now, but the lab manager should check that BG7 sensor when they can."

**Result:** Root cause confirmed (BG7 sensor malfunction). Resolved in 4 turns.

---

### Dialogue 3: "Front Cover Already Present" — Clear Case (Part on Pallet)

**Error:** CP-AM-MAG-002
**Root Cause:** BG8-01 (Workpiece already present)
**Turn Count:** 3
**Path:** Observation → Evidence → Resolution

---

**Turn 1 — Operator:**
"CP-AM-MAG has an error — 'Front cover already present! Check workpiece/sensor BG8.' There's a phone case on the pallet that shouldn't be there."

**Turn 1 — Agent:**
"That's the 'part already present' error. Since you can see the workpiece on the pallet, here's the fix:
1. Carefully remove the workpiece from the pallet
2. Check that the BG8 LED on the I/O module turns **OFF**
3. Press **Repeat** on the HMI

Go ahead and remove the part."

*(Phase 2: error identified, operator already provided evidence. Skipping to Phase 5.)*

---

**Turn 2 — Operator:**
"Removed it. BG8 light went off."

**Turn 2 — Agent:**
"Now press **Repeat** on the HMI. The error should clear and the machine will continue."

---

**Turn 3 — Operator:**
"Pressed Repeat, machine is running. Thanks."

**Turn 3 — Agent:**
"You're welcome. If this keeps happening, it might be worth checking why parts aren't being cleared upstream. Let me know if you need anything else."

**Result:** Root cause confirmed (workpiece on pallet). Resolved in 3 turns.

---

### Dialogue 4: "Front Cover Already Present" — Needs Clarification (Sensor False Positive)

**Error:** CP-AM-MAG-002
**Root Cause:** BG8-02 (Sensor false positive)
**Turn Count:** 4
**Path:** Observation → Evidence (physical + sensor check) → Hypothesis → Resolution

---

**Turn 1 — Operator:**
"Got an error on the magazine station. Something about a front cover being present. But I checked and there's nothing on the pallet."

**Turn 1 — Agent:**
"Can you confirm the HMI says 'Front cover already present! Check workpiece/sensor BG8'?"

*(Phase 2: matching to CP-AM-MAG-002. Confirming error message.)*

---

**Turn 2 — Operator:**
"Yes, that's it. But the pallet is completely empty — no part on it."

**Turn 2 — Agent:**
"Interesting — the sensor thinks there's a part but there isn't one. Can you check the BG8 LED on the I/O module? Is it on or off?"

*(Phase 3: operator already confirmed no workpiece. Need sensor LED to determine root cause.)*

---

**Turn 3 — Operator:**
"BG8 light is on. But there's nothing there."

**Turn 3 — Agent:**
"That's a sensor false positive — BG8 is detecting a part that isn't there. This is likely a sensor misalignment or contamination issue. Here's the workaround:
1. Press **Ignore** on the HMI to proceed
2. Report to your lab manager: sensor **BG8** on **CP-AM-MAG**, base module **CP-F**

Press Ignore and the machine should continue."

*(Phase 3 evidence: no part + BG8 ON = sensor false positive (BG8-02). Phase 4 + 5 combined.)*

---

**Turn 4 — Operator:**
"Done, machine's going. I'll report the BG8 sensor."

**Turn 4 — Agent:**
"The machine should work fine for now. Let me know if the error comes back."

**Result:** Root cause confirmed (BG8 sensor false positive). Resolved in 4 turns.

---

### Dialogue 5: "Magazine is Empty" — Clear Case (Actually Empty)

**Error:** CP-AM-MAG-003
**Root Cause:** BG5-01 (Magazine depleted)
**Turn Count:** 3
**Path:** Observation → Evidence → Resolution

---

**Turn 1 — Operator:**
"The CP-AM-MAG says the magazine is empty. I need to refill it."

**Turn 1 — Agent:**
"Can you confirm the magazine slots are actually empty — no parts left in there?"

*(Phase 2: error identified as CP-AM-MAG-003. Quick evidence check.)*

---

**Turn 2 — Operator:**
"Yeah, completely empty. We've been running all day."

**Turn 2 — Agent:**
"Makes sense. Here's how to refill:
1. Check with your lab manager on the correct workpiece type for the current order
2. Load parts one by one into the magazine slots
3. Verify the **BG5 LED** on the I/O module turns **ON** once parts are loaded
4. Press **Repeat** on the HMI

Let me know once BG5 is on and you've pressed Repeat."

*(Phase 3: magazine empty confirmed. Phase 5 resolution delivered.)*

---

**Turn 3 — Operator:**
"Loaded 10 parts, BG5 light is on, pressed Repeat. Machine is releasing covers again."

**Turn 3 — Agent:**
"You're back in business. If the magazine runs low again, you'll get the same error."

**Result:** Root cause confirmed (empty magazine). Resolved in 3 turns.

---

### Dialogue 6: "Magazine is Empty" — Needs Clarification (Sensor Malfunction)

**Error:** CP-AM-MAG-003
**Root Cause:** BG5-02 (Sensor malfunction)
**Turn Count:** 4
**Path:** Observation → Evidence (conflicting) → Hypothesis → Resolution

---

**Turn 1 — Operator:**
"I just refilled the magazine but the machine still says it's empty. Something's wrong."

**Turn 1 — Agent:**
"That's odd — let me help figure it out. Can you confirm the HMI says 'Magazine is empty! Please refill or check sensor BG5'?"

*(Phase 2: error identified as CP-AM-MAG-003. Operator's report suggests sensor issue.)*

---

**Turn 2 — Operator:**
"Yes. And I loaded a full batch of parts just a few minutes ago — they're all in the slots."

**Turn 2 — Agent:**
"So parts are loaded but the machine doesn't see them. Can you check the BG5 LED on the I/O module — is it on or off?"

*(Phase 3: parts present but error persists. Need sensor confirmation.)*

---

**Turn 3 — Operator:**
"BG5 is off. Even though the parts are right there."

**Turn 3 — Agent:**
"That confirms it — BG5 isn't detecting the parts, so this is a sensor issue rather than an empty magazine. Here's the workaround:
1. Press **Ignore** on the HMI to let the machine continue
2. Report to your lab manager: sensor **BG5** on **CP-AM-MAG**, base module **CP-F**

Press Ignore and the machine should proceed."

*(Phase 3 evidence: parts present + BG5 OFF = sensor malfunction (BG5-02). Phase 4 + 5 combined.)*

---

**Turn 4 — Operator:**
"Pressed Ignore, it's working now. I'll let the lab manager know about BG5."

**Turn 4 — Agent:**
"The machine will run for now. The sensor will need to be checked, but you should be able to continue production."

**Result:** Root cause confirmed (BG5 sensor malfunction). Resolved in 4 turns.

---

## Dialogue Summary

| # | Error | Root Cause | Path Type | Turns | Key Characteristic |
|---|-------|------------|-----------|-------|--------------------|
| 1 | CP-AM-MAG-001 | BG7-01 (missing pallet) | Clear | 3 | Operator provides error message + visual confirmation |
| 2 | CP-AM-MAG-001 | BG7-02 (sensor fault) | Clarification | 4 | Pallet present but sensor disagrees — extra evidence step |
| 3 | CP-AM-MAG-002 | BG8-01 (part present) | Clear | 3 | Operator provides error message + already saw the part |
| 4 | CP-AM-MAG-002 | BG8-02 (sensor false positive) | Clarification | 4 | No part visible but sensor says present — needs LED check |
| 5 | CP-AM-MAG-003 | BG5-01 (empty magazine) | Clear | 3 | Operator already knows magazine is empty |
| 6 | CP-AM-MAG-003 | BG5-02 (sensor fault) | Clarification | 4 | Just refilled but still showing empty — sensor issue |

**Average turns:** 3.5 (all within <5 turn target)

**Pattern observed:**
- Clear cases (physical problem, operator provides evidence): **3 turns**
- Clarification cases (sensor fault, conflicting evidence): **4 turns**

---

*Last updated: Feb 8, 2026*
*Project: P6 Diagnostic Agent Prototype*
