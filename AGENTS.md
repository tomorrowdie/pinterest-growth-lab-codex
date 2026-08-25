## Mandatory intake gate
Before ANY pin content, image concept, planning, or image generation, follow
the pipeline in `.claude/skills/intake-classification/references/INTAKE_CLASSIFICATION.md`.

For Recipe/Keto Phase 1 jobs, Quick Mode is the default:
- 1 Pinterest reference URL is the minimum input.
- The job may auto-generate `MASTER_PROMPT.md` and `SYSTEM_PROMPT.md` from the
  current brief, the current Pinterest reference, Recipe/Keto defaults, and
  safe assumptions.
- Store those assumptions in `jobs/<job_id>/QUICK_MODE_CONTEXT.json`.
- If Pinterest blocks sufficient visual access, request 1 matching screenshot
  for that same URL.
- Do not require the old Master/System interviews or the literal `installed`
  reply unless the user explicitly requests Guided Mode.

Guided Mode remains available when the user explicitly asks for an interview.
Type B grounding, blueprint approval, claim check, Phase 1 no-image rule, and
stateless job isolation remain hard requirements.

### Mode rule
The gate applies ONLY to running pin jobs (producing pin copy, image concepts,
images, or plans for an audience). Development or debugging of pipeline files,
the skill, spec, prompts, scripts, tests, or project tooling skips interviews
and classification entirely. If ambiguous, ask first: "pin job or pipeline
work?"

## Session bootstrap (pin jobs)
- If the user says `start a new pin job`: create `jobs/<job_id>/` (job_id =
  `YYYYMMDD-<slug>`), write the id to `jobs/_active_job.txt`, then use
  Recipe/Keto Quick Mode by default unless Guided Mode is explicitly requested.
- If the user pastes a Pinterest URL or says `continue my pin job`: first read
  `jobs/_active_job.txt`, then load `MASTER_PROMPT.md`, `SYSTEM_PROMPT.md`, and
  `QUICK_MODE_CONTEXT.json` from that job folder if present.
- Verify `SYSTEM_PROMPT.md` ends with `[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]`
  before continuing.
- Resume from the first missing artifact:
  - no Pinterest reference URL -> request 1 Pinterest URL
  - URL visual access blocked and no screenshot -> request 1 matching screenshot
  - no `MASTER_PROMPT.md` / `SYSTEM_PROMPT.md` -> auto-generate Quick Mode
    context, or run Guided Mode interviews if explicitly requested
  - no `QUICK_MODE_CONTEXT.json` and no `INSTALLATION_APPROVED.json` -> create
    Quick Mode context or finish Guided Mode install checkpoint
  - no `classification.json` -> Step 1
  - Type B but no `facts.json` -> Grounding Gate
  - facts/classification complete but no `blueprint.md` -> Step 5 blueprint
  - `blueprint.md` exists but no `BLUEPRINT_APPROVED.json` (`approved: true`) ->
    wait for blueprint approval; do not generate
  - `BLUEPRINT_APPROVED.json` approved -> run `prompts/00_run_job.md`
    (job-aware generation: writes only to `jobs/<job_id>/outputs/`, never root
    `outputs/`)
- Job knowledge lives only in `jobs/<job_id>/` files. Never edit this file or
  `CLAUDE.md` per job.

## Compliance checklist (verify ALL before generating anything)
- [ ] Mode = running pin job (not pipeline development)
- [ ] `jobs/_active_job.txt` set; job folder exists
- [ ] 1 Pinterest reference URL exists for Recipe/Keto Phase 1
- [ ] If URL visual access is blocked, 1 matching screenshot exists
- [ ] `jobs/<job_id>/MASTER_PROMPT.md` exists
- [ ] `jobs/<job_id>/SYSTEM_PROMPT.md` exists and ends with the install marker
      (verified by reading the file back)
- [ ] Either `jobs/<job_id>/QUICK_MODE_CONTEXT.json` exists with
      `"approved_for_quick_mode": true`, or Guided Mode approval is persisted in
      `jobs/<job_id>/INSTALLATION_APPROVED.json`
- [ ] `classification.json` (schema v2) written; `gating_action` is not
      `stop_and_request_grounding_assets`
- [ ] If Type B: `facts.json` exists + required grounding assets present;
      `facts.json` is the only factual source; images reference-edit only
- [ ] If claim-sensitive: no ungrounded outcome claims
- [ ] `jobs/<job_id>/blueprint.md` exists AND
      `jobs/<job_id>/BLUEPRINT_APPROVED.json` shows `"approved": true` before
      running `prompts/00_run_job.md`
- [ ] Generation writes only to `jobs/<job_id>/outputs/`, never root `outputs/`
- [ ] Claim check (`claim_check_report.json`) runs on 100% of drafted pin copy
      before finalizing; zero unresolved risky claims ship

Any unchecked box means stop and request the missing input.
