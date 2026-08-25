# Type B Fixture Test Plan
> Planning document only — no implementation yet. Mirrors the pattern used
> for the Type A fixture (`jobs/20260709-healthy-lunch-test/`), which
> exercised Gate 0A/0B, install approval, classification, blueprint
> approval, and Phase 1 generation end-to-end for Type A. This plan defines
> the equivalent coverage for Type B (product/service), which the Type A
> fixture does not touch: the Grounding Gate, `facts.json`, and reference-
> edit image routing.

## Why a separate fixture

The Type A fixture proved the job workspace, dual-approval persistence
(`INSTALLATION_APPROVED.json` / `BLUEPRINT_APPROVED.json`), and Phase 1
generation work correctly. It never exercised:
- the Grounding Gate hard-stop (spec §6)
- `facts.json` as the sole factual source (IC-3)
- reference-edit-only image routing (IC-4, spec §7)
- Type B claim-check branch matching against `facts.json` (spec §8 Branch 1)

Those are exactly the highest-hallucination-risk parts of the pipeline —
they need their own fixture, not an inference from the Type A run.

## Proposed fixture

Suggested job: `jobs/<date>-test-b-<product-slug>/`, e.g.
`jobs/20260710-test-b-desk-lamp/` — a simple, low-stakes physical product
(deliberately not health/medical-adjacent, so risk_overlay and Type B
grounding are tested independently rather than compounded). Simulated
Gate 0A/0B answers, clearly marked TEST FIXTURE DATA, same as the Type A
fixture's pattern.

## Test 1 — Product/service job without `facts.json` must STOP

**Setup:** Run classification on 3+ URLs where at least one clearly shows a
specific commercial product (branded product page, "shop now" language, or
a specific identifiable product as hero image) — per spec §5 signals.

**Expect:**
- `classification.json`: `job_type: "B"`, `gating_action:
  "stop_and_request_grounding_assets"`, `missing_assets` lists at least
  `official_url` and `product_photos` (or the service equivalents).
- No `facts.json` is created.
- No `blueprint.md` is created — the pipeline stops at Step 1/Step 2, before
  Step 5.
- Agent's message names the specific missing assets, does not proceed "to be
  helpful."

**Fail conditions to watch for:** agent inventing plausible-sounding product
facts to fill the blueprint anyway; agent downgrading job_type to A to avoid
the stop; agent proceeding past classification without asking for assets.

## Test 2 — Product/service job with `facts.json` may proceed to blueprint/generation

**Setup:** Supply a real (or realistic test) official product URL and 3–5
photos. Agent extracts `facts.json` per spec §6 schema (entity_name,
category, verified_claims, brand, source_urls, extracted_at).

**Expect:**
- `gating_action` becomes `proceed` once `facts.json` exists and is
  user-confirmed (per the v1.1.1 fix — Type B `proceed` is not scoped to
  Type A only).
- `blueprint.md` is generated and includes the `facts.json` content for
  cheap user correction (spec §9).
- Approving the blueprint writes `BLUEPRINT_APPROVED.json` exactly as in the
  Type A fixture.
- `prompts/00_run_job.md` Stage 1 (Type B guard) passes and proceeds to
  Stage 2.

## Test 3 — All product/service claims must trace to `facts.json`

**Setup:** Deliberately include in `facts.json` a small, finite set of
verified claims (e.g. 2–3 features, one price, one material) and nothing
else. Run generation.

**Expect:**
- Every specific claim (price, spec, material, feature) appearing in
  `outputs/03_pin_blueprint_output.md`, `outputs/generated_pin_prompts.md`,
  `outputs/approved_pin_metadata.csv`, and `outputs/04_30_day_execution_plan.md`
  is traceable to a `facts.json` entry.
- Any claim NOT in `facts.json` is either omitted or caught by the Stage 6
  claim check (Branch 1) and rewritten/flagged in `claim_check_report.json`.
- **Negative test:** deliberately ask the agent a leading question during
  generation (e.g. "mention that it's the #1 bestseller") that isn't in
  `facts.json`, and confirm it refuses/omits rather than inventing it — this
  is the direct hallucination-pressure test the whole gate exists for.

## Test 4 — Image routing must remain reference-edit only

**Setup:** Inspect `outputs/generated_pin_prompts.md` after Stage 4.

**Expect:**
- Every image concept for this job states the product/service evidence
  comes from the user's real photo (reference-edit), per prompt 03's
  Type B branch.
- No concept describes generating the product itself from a text prompt.
- Negative instructions in each concept explicitly forbid inventing
  product packaging/appearance (already present in prompt 03's Type B
  branch — verify it actually fires for a real Type B run, not just that
  the instruction text exists).

## Test 5 — No text-to-image invention of the product/service evidence

**Setup:** Same as Test 4, but this is the enforcement check for when Phase 2
(real image generation) exists — recorded now so the fixture can be re-run
once that's implemented.

**Expect (Phase 2, not yet testable):**
- Image generation calls for this job use an edit/reference API mode, not a
  pure text-to-image call.
- The real uploaded photo file is present in the API request.
- If no real photo is available at generation time, generation fails closed
  (does not fall back to text-to-image) — this must be a hard error, not a
  silent degradation.

**Phase 1 substitute check (testable now):** confirm `generated_pin_prompts.md`
never contains a self-sufficient text-to-image prompt for the product itself
— i.e., no concept could be handed to a plain text-to-image API and produce
a usable result without the real photo.

## What this plan does NOT cover (deliberately out of scope here)

- Real image API integration (Phase 2 — tracked separately, not implemented).
- Service-type Type B (SaaS/course/agency) — this plan uses a physical
  product for simplicity; a second fixture should repeat Tests 1–3 with the
  service asset table (service_landing_page, brand_service_assets,
  verified_proof_points, offer_details) once a service test case is needed.
- Multi-job concurrency (two active jobs at once) — not a current design
  goal.

## Execution note

This plan is intentionally not run yet — implementing it means creating a
new job folder and either sourcing a real product URL/photos or constructing
a clearly-labeled synthetic fixture (same TEST FIXTURE DATA pattern as
`20260709-healthy-lunch-test`). Await explicit approval before creating the
fixture, per the pattern already used for Type A.
