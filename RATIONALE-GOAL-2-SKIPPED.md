# Rationale: Why Goal 2 (Error Taxonomy) is Skipped for Now

## Summary

Goal 2 (Error Taxonomy & Classification) has been **deferred to post-prototype expansion**. The prototype will proceed directly from Goal 1 (Data Structuring) → Goal 3 (Dialogue Templates) → Goal 4 (Ranking & Error Matching).

---

## Why Taxonomy is Unnecessary for Single-Module Prototype

### Goal 2 Was Designed For Scale

**Original Purpose of Taxonomy:**
- Create hierarchical organization when dealing with **multiple equipment systems**
- Define error categories that span across systems
- Map symptoms to errors across different domains
- Enable classification algorithm to disambiguate among many candidates

**Scope (as originally conceived):**
- CP-F-LINEAR errors
- CP-F-BRANCH errors
- CP-F-ASRS32 errors
- CP-AM-MAG errors
- Cross-system error families (e.g., "sensor faults" appear in multiple systems but need different diagnosis)

### Current Prototype Scope: Single Module

**What We Have:**
- 1 equipment system: CP-AM-MAG
- 3 errors total
- 3 sensors (BG5, BG7, BG8) that follow same diagnostic pattern
- All errors from same pre-condition (conveyor stops at CP-F base module)

**Taxonomy for 3 Errors = Overkill**

```
❌ Unnecessary:
├─ Error Category: Sensor Failures
│  ├─ Subcategory: Detection Sensors
│  │  ├─ BG5 (Magazine full detection)
│  │  ├─ BG7 (Pallet presence)
│  │  └─ BG8 (Front cover presence)
└─ Error Category: Physical Issues
   └─ Missing/Misloaded items

👆 This is complexity we don't need yet.

✅ What We Actually Have:
- 3 errors
- All similar diagnostic pattern (check sensor LED → take action)
- No multi-system relationships to resolve
- No need for hierarchical categorization
```

---

## What Goal 1 Already Provides

The structured data from Goal 1 (`p6_errors_structured.jsonl`) already captures all necessary metadata:

```json
{
  "error_id": "CP-AM-MAG-001",
  "error_name": "No pallet present",
  "root_causes": [...],
  "diagnostic_steps": [...],
  "resolution": {...}
}
```

This is **sufficient for Goal 3 & 4:**
- Goal 3 (Dialogue Templates): Can reference error_id directly
- Goal 4 (Ranking): Can match operator descriptions against error names + symptoms

No taxonomy layer needed between data and algorithms.

---

## When Taxonomy Becomes Essential

Goal 2 should be revisited when:

1. **Expanding to Multiple Systems** (Post-Prototype)
   - Adding CP-F-BRANCH errors
   - Adding CP-F-ASRS32 errors
   - Need to organize ~30 total errors hierarchically

2. **Creating Error Search/Discovery**
   - Operators ask broad questions: "How do I fix sensor issues?"
   - System needs to navigate from category → error

3. **Supporting Error Prediction**
   - Based on historical data, predict which errors are most likely
   - Taxonomy helps define likelihood domains

4. **Building Knowledge Base**
   - Organizing documentation
   - Creating troubleshooting guides by category

---

## Timeline Impact

**Original Plan:**
- Week 1: Goal 1 (Data Structuring)
- Week 2: Goal 2 (Taxonomy) + Goal 3 (Dialogue)
- Week 3-4: Goals 4-6

**Revised Plan (Lean Prototype):**
- Week 1: Goal 1 (Data Structuring) ✅
- Week 1-2: Goal 3 (Dialogue Templates) → **Now**
- Week 2: Goal 4 (Ranking & Matching) → **Now**
- Week 2-3: Goal 5 (Evidence Collection)
- Week 3: Goal 6 (Integration & Testing)

**Benefit:** Faster prototype validation. We can test dialogue & ranking on real scenarios by mid-week 2, rather than mid-week 3.

---

## Decision

**Goal 2 is deferred to: Post-prototype expansion (after we validate Goals 3-6 work on CP-AM-MAG).**

This keeps the prototype **lean, focused, and fast**. We can always add taxonomy when scaling to multiple systems.

---

**Decision Date:** Feb 8, 2026  
**Rationale Author:** Wingman  
**Project:** P6 Diagnostic Agent Prototype
