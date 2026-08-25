# INTAKE_CLASSIFICATION.md
> **Status: LOCKED** — This spec defines the mandatory intake classification gate.
> Agents MUST NOT reopen, redesign, or bypass this pipeline. Follow BLUEPRINT-before-implementation pattern.
> **v1.1 (2026-07-08)** — Additive update: Mode Trigger (§2A), SYSTEM_PROMPT install marker (§4), classification.json v2 (§5), risk_overlay (§5), expanded Type B grounding for services (§6), and clarified image routing for Type B evidence (§7). Locked decisions IC-0A through IC-6 are unchanged; see §11 for new decisions IC-7 through IC-12 added by this revision.
> **v1.1.1 (2026-07-08)** — Patch: closed two ambiguities found in review. §5 `gating_action = proceed` no longer scoped to Type A only (any job_type may proceed once assets and risk-overlay concerns are resolved). §8 claim check now has an explicit Type A + `claim_sensitive` branch that runs without `facts.json`. No locked decisions touched; no section renumbering.

---

## 1. Purpose

Every request first resolves to a **mode** — `development_mode` or `running_job` (Section 2A). For `running_job` requests, every job begins with **two mandatory interview gates (Gate 0A + Gate 0B)** followed by 3+ Pinterest URLs (related pins). Before ANY content or image generation, the agent MUST (1) complete both interviews, (2) confirm the System Prompt is installed as project memory, and (3) classify the job into **Type A (Informational)** or **Type B (Product/Service)** and route it accordingly.

**Why these gates exist:** Type A content (recipes, tips, how-to) can be freely generated from model knowledge. Type B content involves real-world facts (product appearance, features, pricing) that the model does NOT know. Skipping the gates causes severe hallucination in copy and uncontrollable image quality. Hallucination is a **grounding problem, not a prompt engineering problem** — the fix is restricting the source of truth, not asking the model to "be accurate." The interview gates ensure that source of truth is captured from the user BEFORE any generation begins.

---

## 2. Pipeline Overview

This diagram covers the `running_job` path (see Section 2A for mode routing, which precedes everything below).

```
NEW JOB STARTS
      │
      ▼
[GATE 0A] Master Prompt Interview  ──►  MASTER_PROMPT.md   (HARD BLOCK)
      │
      ▼
[GATE 0B] System Prompt Interview  ──►  SYSTEM_PROMPT.md   (HARD BLOCK)
      │
      ▼
User pastes SYSTEM_PROMPT.md into project memory ──► user confirms "installed"
      │
      ▼
3+ Pinterest URLs collected
      │
      ▼
[STEP 1] Intake Classification  ──►  classification.json
      │
      ├── Type A (Informational) ──► Standard generation pipeline
      │
      └── Type B (Product/Service) ──► [STEP 2] Grounding Gate (HARD BLOCK)
                                              │
                                              ▼
                                        facts.json required
                                              │
                                              ▼
                                   [STEP 3] Image strategy routing
                                              │
                                              ▼
                                   [STEP 4] Post-generation claim check
                                              │
                                              ▼
                                   [STEP 5] Blueprint confirmation → generate
```

---

## 2A. Mode Trigger

Every new interaction with this pipeline is first routed into exactly one mode. This determines whether the gates below apply at all.

| Mode | When | Behavior |
|------|------|----------|
| `development_mode` | The user is debugging, editing, testing, or improving the pipeline itself (this spec, `SKILL.md`, prompt files, scripts, schemas, or other project tooling) | Skip Gate 0A, Gate 0B, the install checkpoint, classification, grounding, claim check, and blueprint confirmation entirely. Do the engineering task directly. |
| `running_job` | The user is producing pin copy, images, or a content plan for a real Pinterest audience | Enforce the full pipeline: Gate 0A → Gate 0B → install checkpoint → classification → (Type B: grounding) → claim check → blueprint confirmation. |

### Ambiguity rule
If the mode is not clear from the request (e.g. "let's work on the pinterest project"), ask exactly one routing question:

> **"Are we running a pin job, or working on the pipeline/tools?"**

Route to the answered mode. Do not default to `running_job` and do not default to `development_mode` — an unresolved mode is not a green light to proceed with either path.

### Interaction with the rest of this spec
Sections 3–10 below describe the `running_job` path only. This section does not alter, weaken, or reinterpret any locked decision (IC-0A–IC-6) — it only defines the gate that decides whether those decisions apply to the current request at all. See IC-7 in Section 11.

---

## 3. GATE 0A — Master Prompt Interview (MANDATORY)

### Rule
The agent MUST NOT accept Pinterest URLs, classify, or generate anything until this interview is complete. The agent opens every new job with:

> **"Before we design anything, I need to interview you to build a Master Prompt for your role. This takes 5 minutes and prevents wasted output later."**

### Trigger prompt (agent runs this verbatim as the interview frame)
```
Step 1: Please interview me to build a MASTER PROMPT for my role as a
"[user's role / business — e.g. founder of a nail art e-commerce brand
selling press-on nails to US millennials]"
```

### Interview question bank (ask one at a time, adapt follow-ups)
1. **Role & business** — What exactly do you do / sell? Who pays you and for what?
2. **Audience** — Who is the ideal Pinterest viewer? (demographics, intent, pain point)
3. **Offer** — What is the ONE action a pin should drive? (email signup, product page visit, booking, download)
4. **Positioning** — What makes you different from the 10 competitors a user sees on the same board?
5. **Proof** — What real credentials, results, or social proof may we reference? (only verifiable items)
6. **Voice** — 3 adjectives for brand tone + 1 brand you'd NEVER sound like
7. **Constraints** — Topics, claims, or styles that are forbidden (compliance, brand rules, platform policy)
8. **Success metric** — How will you judge the 30-day plan? (saves, outbound clicks, leads, sales)

### Exit criteria
All 8 areas answered → agent compiles **`MASTER_PROMPT.md`** and shows it to the user for confirmation. Vague answers ("just make it good") → agent probes with concrete options; it MUST NOT fill gaps with assumptions.

### Output — `MASTER_PROMPT.md` structure
```
ROLE: ...
BUSINESS & OFFER: ...
AUDIENCE: ...
DESIRED ACTION (lead goal): ...
POSITIONING / DIFFERENTIATION: ...
VERIFIED PROOF POINTS: ...
BRAND VOICE: ...
HARD CONSTRAINTS (never do): ...
SUCCESS METRIC: ...
```

---

## 4. GATE 0B — System Prompt Interview (MANDATORY)

### Rule
Runs immediately after Gate 0A is confirmed. The agent frames it as:

```
Step 2: Please interview me to create a SYSTEM PROMPT for
"[the pin design agent — e.g. a Pinterest lead-generation designer
for my brand]"
```

### Purpose
Gate 0A captured **who the user is**. Gate 0B converts that into **standing operating instructions for the design agent**: output format rules, pin copy formulas, image style guardrails, CTA rules, and the grounding rule (facts.json only, for Type B).

### Interview focus (shorter — most inputs derive from MASTER_PROMPT.md)
1. Pin format preferences (ratio, text overlay density, template style)
2. Copy formula preference (curiosity hook vs benefit-led vs listicle)
3. CTA wording rules (exact phrases allowed / banned)
4. Language(s) of output
5. Review cadence — approve every pin, or batch approve via blueprint only?

### Output — `SYSTEM_PROMPT.md`
A complete, paste-ready system prompt that embeds: MASTER_PROMPT.md content, the Type A/B routing rule, the facts.json grounding rule (Section 6), and the image routing rule (Section 7). The document MUST end with the literal install marker on its own line, as the final line of the file:

```
[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]
```

### ⛔ Installation checkpoint (HARD BLOCK)
After generating `SYSTEM_PROMPT.md`, the agent MUST say:

> **"Please paste this System Prompt — including the final `[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]` marker line — into your project as memory (project instructions / CLAUDE.md) now. Reply 'installed' when done — I cannot proceed to URL intake until then."**

The agent MUST wait for explicit user confirmation. No confirmation → no Step 1. The agent MUST NOT simulate or assume installation.

### Marker verification (HARD BLOCK)
Step 1 may proceed **only if both** of the following hold:
1. The user has explicitly replied "installed", AND
2. The literal marker `[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]` is visible in the current project context (e.g. project instructions / CLAUDE.md) that the agent can actually read.

If the user says "installed" but the agent cannot see the marker in project context, the agent MUST NOT proceed. It must stop and say:

> **"I don't see the `[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]` marker in project memory yet. Please paste the full SYSTEM_PROMPT.md, including that marker line, and confirm again."**

A confirmation without a visible marker is treated as an unverified installation, not a pass.

---

## 5. STEP 1 — Intake Classification

### Input
- Scraped data from 3+ Pinterest pin URLs: title, description, board name, image analysis (via Claude vision), destination link domain if available.

### Task
Classify the job as exactly one of:

| Type | Definition | Examples |
|------|-----------|----------|
| **A — Informational / Content** | Generic knowledge topics. No specific real-world entity whose facts must be accurate. | Recipes, diet tips, workout plans, home decor ideas, aesthetic moodboards, how-to guides, quotes |
| **B — Product / Service** | A specific physical product, branded service, or business whose real attributes (appearance, features, price, claims) matter. Includes physical products, branded services, SaaS, courses, agencies, local services, and any other commercial offer. | E-commerce products, SaaS tools, local services, branded merchandise, courses for sale, agencies, consultancies |

### Classification signals (in priority order)
1. **Destination link domain** — product listing / shop domain (amazon, etsy, shopify storefront, brand site) → strong Type B signal
2. **Image content** — a specific identifiable product as the hero subject → Type B
3. **Pin copy** — pricing, brand names, "shop now", SKU-like language → Type B
4. **Topic genericness** — if the pin works with the brand removed and nothing is lost → Type A

### Ambiguity rule
- If ≥1 of the 3+ pins is clearly Type B → classify the **whole job as Type B**. (Fail closed, never fail open.)
- If genuinely uncertain after applying all signals → classify as **Type B** and let the grounding gate resolve it.

### Risk overlay (independent of job_type)
Every job also receives a `risk_overlay`, assessed independently of Type A/B classification:

| Overlay | Meaning |
|---------|---------|
| `normal` | No claim-sensitive or commercial-entity signals detected. |
| `claim_sensitive` | Topic involves health, medical, weight loss, supplements, finance, legal, income claims, child safety, guarantees, or other regulated claims. |
| `commercial_entity` | Job is Type B (a specific commercial entity is involved) but not claim-sensitive. |

Rules:
- If the topic touches health, medical, weight loss, supplements, finance, legal, income claims, child safety, guarantees, or other regulated-claim territory → `risk_overlay = "claim_sensitive"`, regardless of job_type. A Type A recipe/diet pin set can be `claim_sensitive` (e.g. weight-loss claims) just as easily as a Type B supplement product.
- Claim-sensitive content MUST avoid specific outcome claims ("lose 10 lbs in 2 weeks", "cures", "guaranteed income") unless the claim is grounded in `facts.json` (Type B) or is a well-established generic fact requiring no entity-specific grounding (Type A). When in doubt, omit the specific claim rather than soften it.
- If job_type = B and risk_overlay is not otherwise claim_sensitive → `risk_overlay = "commercial_entity"`.
- Type A jobs with no claim-sensitive signals → `risk_overlay = "normal"`.

### Gating action
Classification also records the `gating_action` the agent must take next:

| gating_action | When |
|---------------|------|
| `proceed` | No missing required assets and no unresolved risk-overlay concerns, regardless of job_type. For Type B, this requires facts.json to exist and required product/service grounding assets (Section 6) to be present. |
| `stop_and_request_grounding_assets` | Type B and required grounding assets (Section 6) are missing. |
| `flag_for_review` | claim_sensitive overlay present; generation may proceed only with specific-outcome claims omitted, surfaced in the Section 9 blueprint review. |

### Output — `classification.json` (schema v2)
```json
{
  "schema_version": 2,
  "mode": "running_job",
  "job_type": "A" | "B",
  "risk_overlay": "normal" | "claim_sensitive" | "commercial_entity",
  "gating_action": "proceed" | "stop_and_request_grounding_assets" | "flag_for_review",
  "missing_assets": ["official_url", "product_photos"],
  "confidence": 0.0-1.0,
  "signals": ["destination domain is shopify storefront", "hero product in 2/3 images"],
  "detected_entity": "brand or product name if Type B, else null",
  "pins_analyzed": [
    { "url": "...", "individual_type": "A" | "B", "reason": "..." }
  ]
}
```

`missing_assets` is `[]` when nothing is missing. Its values are drawn from the asset names in Section 6's grounding tables (e.g. `official_url`, `product_photos`, `service_landing_page`, `brand_service_assets`).

**Agent MUST output this file and STOP if `gating_action = "stop_and_request_grounding_assets"`.** Do not proceed "to be helpful."

---

## 6. STEP 2 — Grounding Gate (Type B only)

### Hard block rule
Type B generation is **FORBIDDEN** until the user supplies the required assets for the entity kind. When the required assets are missing, the agent MUST set `gating_action = "stop_and_request_grounding_assets"` in `classification.json`, list the missing items in `missing_assets`, and stop.

**Products** (physical goods, branded merchandise):

| Asset | Asset key | Required | Purpose |
|-------|-----------|----------|---------|
| Official product URL (listing page) | `official_url` | ✅ Yes | Scraped into facts source |
| 3–5 real product photos | `product_photos` | ✅ Yes | Image generation reference (see Step 3) |
| Brand kit (logo, colors, tone) | `brand_kit` | Optional | Styling consistency |

**Services** (branded services, SaaS, courses, agencies, local services, other commercial offers):

| Asset | Asset key | Required | Purpose |
|-------|-----------|----------|---------|
| Official landing page | `service_landing_page` | ✅ Yes | Scraped into facts source |
| Brand/service assets — logo, product screenshots, founder/team photo | `brand_service_assets` | ✅ Yes | Image generation reference (see Step 3) |
| Verified proof points (testimonials, results, credentials) | `verified_proof_points` | ✅ Yes | Grounded claims for copy; unverifiable proof is not usable |
| Offer details (pricing, packages, scope) | `offer_details` | ✅ Yes | Grounded claims for copy |
| Extended brand kit (full style guide) | `brand_kit` | Optional | Styling consistency |

### Extraction task
Scrape the official URL + user inputs into a single **`facts.json`**:

```json
{
  "entity_name": "",
  "category": "",
  "verified_claims": {
    "features": [],
    "pricing": null,
    "materials_ingredients": [],
    "dimensions_specs": [],
    "usp": []
  },
  "brand": { "tone": "", "colors": [], "audience": "" },
  "source_urls": [],
  "extracted_at": "ISO8601"
}
```

### The grounding rule (core anti-hallucination mechanism)
> **During ALL downstream generation, the only permitted source of factual claims about the entity is `facts.json`.**
> - A claim exists in facts.json → may be used verbatim or paraphrased
> - A claim does NOT exist in facts.json → either omit it, or use generic non-factual phrasing ("premium quality", "loved by customers" style is still discouraged; prefer omission)
> - NEVER invent: prices, specs, ingredients, certifications, guarantees, statistics, review counts, effect claims

---

## 7. STEP 3 — Image Generation Routing

| Job type | Method | Rule |
|----------|--------|------|
| Type A | Text-to-image (Fal AI / Nano Banana / Gemini Flash) | Standard pipeline, free generation |
| Type B | **Image editing / reference mode ONLY** | The product/service evidence itself MUST come from the user's real assets (product photos, screenshots, founder/team photos). Generate only backgrounds, lifestyle scenes, composition, and text overlays. |

**FORBIDDEN for Type B:** text-to-image generation of the product or service evidence itself — this includes physical products, app/software screenshots, and any other visual proof of the real entity. This is a physical limitation of image models — the output will not match the real entity and quality cannot be controlled by prompting. Generated pixels may only contribute backgrounds, lifestyle scenes, composition, and text overlays around the real, user-supplied evidence.

---

## 8. STEP 4 — Post-Generation Claim Check

After the 30-day plan and all pin copy are generated, run a validation pass on 100% of generated copy (IC-5). Which branch applies depends on `job_type` and `risk_overlay` from `classification.json`:

### Branch 1 — Type B (any risk_overlay)
1. Extract every **specific claim** from all generated copy (price, spec, ingredient, effect, statistic, guarantee).
2. Match each claim against `facts.json`.
3. For each unmatched claim:
   - `action: "rewrite_generic"` — rewrite to remove the factual assertion, OR
   - `action: "flag"` — surface to user in the blueprint review
4. Output `claim_check_report.json` listing every claim, its match status, and action taken.

Zero unmatched claims may ship without user acknowledgment.

### Branch 2 — Type A with `risk_overlay = claim_sensitive`
There is no `facts.json` for Type A, so matching is against claim category, not an entity fact source:
1. Extract every claim touching health, weight loss, medical, finance, legal, income, child safety, guarantees, or other regulated-outcome territory.
2. Allow only well-established generic educational claims (e.g. "drinking water supports digestion"). Everything else is treated as risky.
3. For each risky claim — specific outcome claims, guarantees, statistics, diagnosis/treatment implications, or unsafe advice (e.g. "lose 10 lbs in 2 weeks", "cures diabetes", "guaranteed income", "safe for all babies") — same two actions as Branch 1:
   - `action: "rewrite_generic"` — rewrite to remove the risky assertion, OR
   - `action: "flag"` — surface to user in the blueprint review
4. Output `claim_check_report.json` listing every risky claim, its status, and action taken.

Zero risky claims may ship without user acknowledgment.

### Type A with `risk_overlay = normal`
No entity facts and no claim-sensitive signals are present, so there is nothing for either branch to check. IC-5's 100%-of-copy requirement is satisfied because Section 5 classification already confirmed the absence of claim-sensitive signals before generation began.

---

## 9. STEP 5 — Blueprint Confirmation (review-before-implementation)

Before batch generation begins, present to the user in ONE review document:

1. `classification.json` result + reasoning
2. `facts.json` (Type B only) — user can correct/add facts here cheaply
3. Image strategy chosen (text-to-image vs reference-edit)
4. Sample: 1 pin copy + 1 image concept

**Only after explicit user confirmation** does batch generation of the full 30-day plan begin. Editing facts at this stage is cheap; discovering hallucination after 30 days of assets is expensive.

---

## 10. Agent Compliance Checklist

Before generating anything, the agent must be able to answer YES to all:

- [ ] Mode was determined: `running_job` (per Section 2A) — if `development_mode`, this checklist does not apply
- [ ] Gate 0A complete: MASTER_PROMPT.md exists and was confirmed by user
- [ ] Gate 0B complete: SYSTEM_PROMPT.md exists and was confirmed by user
- [ ] User explicitly confirmed the System Prompt is **installed** in project memory ("installed")
- [ ] The `[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]` marker is visible in current project context
- [ ] classification.json (schema v2) exists for this job, with `mode`, `job_type`, `risk_overlay`, and `gating_action` set
- [ ] `gating_action` is `proceed` or `flag_for_review` — not `stop_and_request_grounding_assets`
- [ ] If Type B (product): facts.json exists and was confirmed by user; official URL and 3–5 real product photos are available
- [ ] If Type B (service): facts.json exists and was confirmed by user; service landing page, brand/service assets, verified proof points, and offer details are available
- [ ] Image method matches the routing table in Step 3
- [ ] If `risk_overlay = claim_sensitive`: specific outcome claims are either grounded in facts.json or omitted
- [ ] Claim check is scheduled as a post-generation step
- [ ] Blueprint was confirmed by user before batch generation

**If any box is unchecked → STOP and request the missing input. Do not improvise.**

---

## 11. Locked Decisions

| ID | Decision | Rationale |
|----|----------|-----------|
| IC-0A | Master Prompt interview is mandatory and precedes ALL intake; agent asks, never assumes | User context is the first grounding layer; assumptions here compound into hallucination downstream |
| IC-0B | System Prompt interview is mandatory; output must be pasted into project memory and user must reply "installed" before Step 1 | Persistent memory ensures every session inherits the same rules; unverified installation = broken grounding |
| IC-1 | Classification is a dedicated first LLM call (or merged into P5 reverse-engineering output) | Cheap, deterministic gate before expensive generation |
| IC-2 | Mixed jobs fail closed to Type B | Never risk hallucination to save one user prompt |
| IC-3 | facts.json is the ONLY factual source for Type B | Grounding, not prompting, prevents hallucination |
| IC-4 | Type B product images = reference-edit only, never text-to-image | Physical model limitation, not tunable |
| IC-5 | Claim check runs on 100% of generated copy | Cheap validation vs expensive reputation damage |
| IC-6 | Blueprint confirm before batch generation | Consistent with Pin Factory / loop-kit review pattern |
| IC-7 | Every request is routed to `development_mode` or `running_job` before any other gate; ambiguous mode → ask one routing question | Interviewing a user who is debugging the tool wastes time and erodes trust in the gate; but silently skipping gates for a real job risks hallucination |
| IC-8 | SYSTEM_PROMPT.md must end with the literal marker `[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]`; Step 1 requires both the user's "installed" reply AND the marker visible in project context | A verbal "installed" alone is unverifiable; requiring the marker closes the gap between claimed and actual installation |
| IC-9 | classification.json is schema v2: adds `mode`, `risk_overlay`, `gating_action`, `missing_assets` alongside the original `job_type`, `confidence`, `signals`, `detected_entity`, `pins_analyzed` | Makes the gate's decision machine-checkable (mode, risk, and blocking reason) instead of just Type A/B |
| IC-10 | `risk_overlay` (`normal` / `claim_sensitive` / `commercial_entity`) is assessed independently of `job_type`; health, medical, weight loss, supplements, finance, legal, income, child safety, guarantee, or other regulated-claim topics are always `claim_sensitive` | Type A content can carry claim risk (e.g. weight-loss recipes) just as easily as Type B; risk and entity-type are separate axes |
| IC-11 | Type B grounding assets are split by entity kind: products require official URL + 3–5 real photos; services require landing page + brand/service assets + verified proof points + offer details; missing required assets force `gating_action = stop_and_request_grounding_assets` | Services (SaaS, courses, agencies, local services) have no product SKU but still make real-world claims that need grounding; a single products-only asset list under-specifies what a service job actually needs |
| IC-12 | Type B image routing forbids text-to-image of "product/service evidence" broadly (physical products, screenshots, founder/team photos), not just physical products; generated pixels may only supply background/scene/composition/overlay | Extending Type B beyond physical products (IC-11) means the image-routing forbidden-list must extend the same way, or SaaS/service jobs could bypass the reference-edit-only rule by generating a fake screenshot |

New decisions IC-7–IC-12 are additive extensions layered on top of IC-0A–IC-6, which remain unchanged and settled.

Agents: these decisions are settled. Do not propose alternatives unless the user explicitly reopens them.
