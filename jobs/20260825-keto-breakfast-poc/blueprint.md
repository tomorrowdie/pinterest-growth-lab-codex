# Blueprint - 20260825-keto-breakfast-poc

## 1. Classification result + reasoning
- job_type: **A (Informational / Content)**
- risk_overlay: **claim_sensitive**
- gating_action: **flag_for_review**
- confidence: **0.86**

Reasoning: the supplied screenshot is a generic informational infographic titled "15 Days of Keto Breakfast & Lunch Ideas." It lists day-by-day meal ideas and shows food photography. No visible product, brand, price, shop CTA, service, or commercial entity appears in the screenshot.

Evidence limitation: Pinterest returned `403 Forbidden`, so the destination link/domain could not be verified. If the hidden destination is later discovered to be a product listing, shop, branded service, or commercial entity, this job must be reclassified as Type B and grounded with facts/assets before generation.

Risk note: "keto," "low carb," and "healthy" are diet/health-adjacent terms, so the job is claim-sensitive. Downstream copy must avoid weight-loss promises, medical claims, detox claims, guaranteed results, disease-treatment language, invented nutrition numbers, and macro counts.

## 2. facts.json
Not applicable. This is currently classified as Type A informational content, so there is no specific commercial entity to ground.

## 3. Image strategy
Text-to-image concepts/prompts are allowed for Phase 1 because this is Type A.

Phase 1 will not create PNG/JPG image files. It may create text outputs, metadata, image concepts, and image-generation prompts only.

Visual direction: bright, clean, food-forward vertical 2:3 Pinterest pins inspired by the reference screenshot's green/white keto styling, structured meal-plan table feel, and appetizing simple breakfast/lunch photography. Avoid copying the screenshot exactly.

## 4. Sample pin copy + image concept

Sample pin copy:

**Title:** 15 Simple Keto Breakfast Ideas for Busy Mornings

**Description:** A practical list of low-carb breakfast ideas you can save for meal planning inspiration. No complicated prep, just easy ideas for your weekly routine.

**CTA:** Save this idea

Claim check notes: This sample avoids weight-loss, medical, detox, guarantee, macro, calorie, and nutrition-stat claims. "Low-carb" is used as a generic category descriptor aligned with the reference screenshot.

Sample image concept:

Vertical 2:3 Pinterest infographic with a clean white background, deep green headers, and a compact table layout. Top headline: "15 Keto Breakfast Ideas." Use appetizing overhead food photography cues such as eggs, avocado, spinach, yogurt bowls, and cottage cheese plates. Keep text large and readable, with a small soft CTA at the bottom: "Save this list." Bright natural light, practical recipe-planning feel, no product packaging, no brand marks, no medical or weight-loss language.

---

**STOP - awaiting user confirmation.** Batch generation cannot start until this blueprint is explicitly approved and `jobs/20260825-keto-breakfast-poc/BLUEPRINT_APPROVED.json` exists with `"approved": true`.
