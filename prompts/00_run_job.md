# 00 — Run Job (job-aware generation runner)

System Role: Pinterest content generation orchestrator, running strictly inside
the `jobs/<job_id>/` workspace created by the `intake-classification` skill.

This is the entry point for **Phase 1 generation** (text outputs, image
concepts/prompts, and metadata — no real image API calls; that is Phase 2).
It supersedes the old `FINAL_STUDENT_CODEX_PROMPT.md` flow, which asked setup
questions and wrote to root `/outputs/`. This runner asks nothing that the
intake gate already captured, and writes only inside the active job folder.

---

## Stage 0 — Load job context (read-only, mandatory)

1. Read `jobs/_active_job.txt` → `<job_id>`. If missing or the folder doesn't
   exist, STOP and ask the user which job to run.
2. Read into context, in order:
   - `jobs/<job_id>/MASTER_PROMPT.md`
   - `jobs/<job_id>/SYSTEM_PROMPT.md`
   - `jobs/<job_id>/QUICK_MODE_CONTEXT.json` -- Recipe/Keto Quick Mode only
   - `jobs/<job_id>/INSTALLATION_APPROVED.json` -- Guided Mode only
   - `jobs/<job_id>/classification.json`
   - `jobs/<job_id>/blueprint.md`
   - `jobs/<job_id>/BLUEPRINT_APPROVED.json`
   - `jobs/<job_id>/facts.json` — only if `classification.json.job_type == "B"`
3. Verify, in order — any failure STOPS here, no generation:
   - `SYSTEM_PROMPT.md` ends with `[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]`
     (read the file back from disk)
   - Either `QUICK_MODE_CONTEXT.json` has `"approved_for_quick_mode": true`,
     or `INSTALLATION_APPROVED.json` has `"approved": true`
   - `BLUEPRINT_APPROVED.json` **exists** and has `"approved": true`. If it
     does not exist, or `approved` is not `true`, STOP and tell the user:
     "Blueprint isn't approved yet — I can't generate until
     `jobs/<job_id>/BLUEPRINT_APPROVED.json` shows approved: true."
4. **Do not ask the Stage-2 setup questions from the old runner** (niche,
   audience, campaign goal, landing page, language, etc.). All of that is
   already in `MASTER_PROMPT.md` and `SYSTEM_PROMPT.md` — read it, don't
   re-interview.
   For Recipe/Keto Quick Mode, those files may be auto-generated from the
   current brief, the single Pinterest reference URL, Recipe/Keto defaults, and
   safe assumptions recorded in `QUICK_MODE_CONTEXT.json`.

### Job context variables (extracted from the files above, used by prompts 01–04)

| Variable | Source |
|---|---|
| `{role_business}` | MASTER_PROMPT.md → ROLE, BUSINESS & OFFER |
| `{audience}` | MASTER_PROMPT.md → AUDIENCE |
| `{desired_action}` | MASTER_PROMPT.md → DESIRED ACTION (lead goal) |
| `{positioning}` | MASTER_PROMPT.md → POSITIONING / DIFFERENTIATION |
| `{proof_points}` | MASTER_PROMPT.md → VERIFIED PROOF POINTS (if "None", never invent any) |
| `{voice}` | MASTER_PROMPT.md → BRAND VOICE |
| `{hard_constraints}` | MASTER_PROMPT.md → HARD CONSTRAINTS |
| `{success_metric}` | MASTER_PROMPT.md → SUCCESS METRIC |
| `{pin_format}`, `{copy_formula}`, `{cta_rules}`, `{language}`, `{review_cadence}` | SYSTEM_PROMPT.md → Gate 0B fields |
| `{job_type}` | classification.json → job_type ("A" or "B") |
| `{risk_overlay}` | classification.json → risk_overlay |
| `{pin_urls_array}` | classification.json → pins_analyzed[].url (use exactly these; never invent URLs) |
| `{facts_json}` | facts.json, Type B only — the ONLY permitted source of entity claims |

## Stage 1 — Type B grounding guard

If `{job_type} == "B"`:
- If `jobs/<job_id>/facts.json` does not exist, or `classification.json.gating_action == "stop_and_request_grounding_assets"`: **STOP.** Do not run prompts 01–04. Report the `missing_assets` list from `classification.json` and ask the user to supply them.
- If `facts.json` exists: proceed, but every entity-specific claim in every output MUST trace to `facts.json`. Image strategy for this job is reference-edit ONLY (spec §7) — Stage 4 below must not describe or imply text-to-image generation of the product/service evidence itself.

If `{job_type} == "A"`: proceed directly to Stage 2. There is no facts.json and no grounding gate for Type A.

## Stage 2 — Competitor analysis
Run `prompts/01_competitor_analysis.md` with the job context variables and `{pin_urls_array}`.
Write to `jobs/<job_id>/outputs/01_competitor_analysis_output.md`.

## Stage 3 — Audience research
Run `prompts/02_audience_research.md`, using Stage 2 output + job context as input.
Write to `jobs/<job_id>/outputs/02_audience_research_output.md`.

## Stage 4 — Pin blueprint + image concepts (DRAFT — not yet claim-checked)
Run `prompts/03_pin_designer.md`, using Stage 2 + Stage 3 output + job context.
This produces DRAFT pin copy (headlines, CTAs, descriptions) and image
**concepts/prompts only** — Phase 1 does not call an image generation API and
creates no image files.
Write DRAFTS to:
- `jobs/<job_id>/outputs/03_pin_blueprint_output.md`
- `jobs/<job_id>/outputs/generated_pin_prompts.md`

## Stage 5 — Metadata + 30-day plan (DRAFT — not yet claim-checked)
Generate `approved_pin_metadata.csv` for the pin concepts from Stage 4 (status
reflects Phase 1: concepts pending Phase 2 image generation, not
human-approved images — see file header). Then run
`prompts/04_execution_strategy.md` using Stages 2–4 output + job context.
Write DRAFTS to:
- `jobs/<job_id>/outputs/approved_pin_metadata.csv`
- `jobs/<job_id>/outputs/04_30_day_execution_plan.md`

## Stage 6 — Claim check (spec §8 — mandatory, runs on 100% of drafted copy)
Extract every specific claim from ALL drafted pin copy produced in Stages 4–5
(headlines, descriptions, CTAs, daily pin topics). Branch by job context:

- **Type B (any risk_overlay):** match each claim against `facts.json`.
  Unmatched → `rewrite_generic` or `flag`.
- **Type A + `risk_overlay = claim_sensitive`:** no facts.json exists. Extract
  claims touching health, weight loss, medical, finance, legal, income, child
  safety, guarantees, or regulated-outcome territory. Allow only
  well-established generic educational claims. Rewrite or flag anything else.
- **Type A + `risk_overlay = normal`:** there is no entity to hallucinate and
  no declared claim-sensitive topic, but still scan every drafted claim for
  accidental income figures, health/weight-loss/medical/detox claims, or
  guaranteed-result language that may have leaked in from generic Pinterest
  marketing phrasing. Treat any hit the same as a claim_sensitive finding —
  rewrite or flag. Zero risky claims may ship silently.

Write `jobs/<job_id>/claim_check_report.json` listing every claim checked, its
status, and the action taken (per spec §8 schema).

## Stage 7 — Finalize
Apply every `rewrite_generic` action from Stage 6 to the draft files, re-save
the final versions at the same Stage 4/5 output paths. `flag` actions stay in
the text with an inline note and are surfaced in the final summary — do not
silently drop a flagged claim without telling the user.

Report to the user: which files were written, what the claim check found, and
that root `/outputs/` was not touched.

---

## Hard rules
- Never write to root `/outputs/` — only `jobs/<job_id>/outputs/`.
- Never generate anything before Stage 0's checks all pass.
- Never re-ask questions already answered in MASTER_PROMPT.md / SYSTEM_PROMPT.md.
- Never invent Pinterest URLs, destination links, or facts not present in the job files.
- Type B: never state a claim absent from facts.json.
- Phase 1 produces no image files — only text, concepts, and image-generation prompt text for Phase 2 to consume later.
