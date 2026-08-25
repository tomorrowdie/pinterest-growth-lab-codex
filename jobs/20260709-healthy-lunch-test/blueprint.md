# Blueprint — 20260709-healthy-lunch-test
> ⚠️ TEST FIXTURE DATA — simulated Step 5 review document for a pipeline test.
> Per IC-6, batch generation MUST NOT begin until the user explicitly confirms
> this blueprint. This test intentionally STOPS here.

## 1. Classification result + reasoning
- job_type: **A (Informational)** — provisional, confidence 0.55
- risk_overlay: **normal** — no weight-loss/detox/medical/supplement/guarantee
  claims found in the available evidence
- gating_action: **proceed** (no missing assets, no unresolved risk concerns)
- ⚠️ Evidence limitation: Pinterest served login-wall/partial pages. Only page
  titles were inspectable; destination link domains could NOT be verified.
  This is a topic-level classification, not a fully verified URL classification.
  See classification.json → evidence_limitations.

## 2. facts.json
Not applicable — Type A job, no entity grounding required.

## 3. Image strategy
Text-to-image (Type A routing per spec Section 7). Vertical 2:3 pins.
No product/service evidence involved, so no reference-edit constraint applies.

## 4. Sample pin (1 copy + 1 image concept)

**Sample pin copy** (benefit-led hook + simple curiosity, soft CTA):
> **Title:** 5 Healthy Lunches You Can Pack in 10 Minutes
> **Description:** Simple, realistic lunches for busy workdays — no extreme
> diets, no fancy ingredients, just food you'll actually eat. Get the free
> 7-day lunch plan.
> **CTA:** Get the free lunch plan

Constraint check: no weight-loss promises, no medical/detox claims, no
guaranteed results, no statistics or credentials. ✅ passes hard constraints.

**Sample image concept:**
Vertical 2:3 pin. Bright, clean overhead shot of a simple packed lunch box
(grain bowl, vegetables, fruit) on a light kitchen counter. Warm natural
light. Text overlay top third: "5 Healthy Lunches — 10 Minutes Each".
Small soft CTA band at bottom: "Free 7-day lunch plan". Friendly, practical,
clean aesthetic — not diet-marketing styling.

---

**STOP — awaiting user confirmation.** Batch generation of the 30-day plan
does not start until the user approves this blueprint (IC-6). Additionally,
batch generation itself is NOT implemented inside the intake skill — it is
handled by the separate generation workflow (see final test report).
