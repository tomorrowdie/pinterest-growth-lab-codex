# Campaign Calendar Layer

This folder stores explicit campaign state. It is persistent project data, not
LLM memory.

## State Boundaries

- Global workflow rules stay in `AGENTS.md`, `RUN_ME_FIRST.md`, `prompts/`,
  `.agents/`, and `.claude/`.
- Campaign state lives in `campaigns/<campaign_id>/`.
- Current job context lives only in `jobs/<job_id>/`.

Previous job outputs are artifacts, not memory. A new job must not load prior
audience research, competitor analysis, keywords, CTA, visual style,
blueprints, image prompts, URLs, screenshots, or generated assets unless the
user explicitly supplies them again for the current job.

## Start New Job

1. Create a new job ID.
2. Create a fresh `jobs/<job_id>/` folder.
3. Update `jobs/_active_job.txt` to the new job ID.
4. Load global workflow rules.
5. If launched from a calendar, load only the selected week brief and asset
   requirements.
6. Do not load previous job outputs or root-level legacy files.
7. Wait for the current job's URLs, screenshots, and brief.

`Continue existing job` means resume the job named in `jobs/_active_job.txt`.
`Start new job` means create a fresh folder and replace `_active_job.txt`.
The active-job pointer must never silently turn a new job into a resumed old
job.

## Legacy Locations

These root-level paths are legacy/shared locations and are not valid inputs for
new clean jobs:

- `MASTER_PROMPT.md`
- `inputs/`
- `outputs/`

Use `jobs/<job_id>/MASTER_PROMPT.md`, `jobs/<job_id>/inputs/`, and
`jobs/<job_id>/outputs/` instead.
