## Mandatory intake gate
Every new running pin job MUST start with the `intake-classification` skill
(.claude/skills/intake-classification/). Pipeline development work skips the
job gates.

For Recipe/Keto Phase 1 jobs, Quick Mode is the default:
- 1 Pinterest reference URL is the minimum input.
- `MASTER_PROMPT.md` and `SYSTEM_PROMPT.md` may be auto-generated from the
  current brief, current Pinterest reference, Recipe/Keto defaults, and safe
  assumptions.
- Store assumptions in `jobs/<job_id>/QUICK_MODE_CONTEXT.json`.
- If Pinterest blocks sufficient visual access, request 1 matching screenshot.
- Do not require Master/System interviews or the literal `installed` reply
  unless the user explicitly requests Guided Mode.

Type B grounding, blueprint approval, claim check, Phase 1 no-image rule, and
stateless job isolation remain hard requirements.

## Session bootstrap (pin jobs)
- If the user says `start a new pin job`: create `jobs/<job_id>/` (job_id =
  `YYYYMMDD-<slug>`), write the id to `jobs/_active_job.txt`, then use
  Recipe/Keto Quick Mode unless Guided Mode is explicitly requested.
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
  `AGENTS.md` per job.
