# Job Workspace

Per-job artifacts for the Pinterest intake pipeline. Both Claude Code and Codex
read these files into context at session start — job knowledge is NEVER stored
in `CLAUDE.md` or `AGENTS.md`. Full spec: Section 2B of
`.claude/skills/intake-classification/references/INTAKE_CLASSIFICATION.md`.

## Structure

```
jobs/
├── _active_job.txt              ← the active <job_id> (one line); created when a job starts
└── <job_id>/                    ← job_id = YYYYMMDD-<slug>, e.g. 20260709-pizza-oven
    ├── MASTER_PROMPT.md         ← Gate 0A output
    ├── SYSTEM_PROMPT.md         ← Gate 0B output; final line MUST be [PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]
    ├── INSTALLATION_APPROVED.json ← approval record, written when the user replies `installed`
    ├── classification.json      ← Step 1 output (schema v2)
    ├── facts.json               ← Step 2 output (Type B only)
    ├── blueprint.md             ← Step 5 review document
    ├── BLUEPRINT_APPROVED.json  ← approval record, written when the user approves the blueprint
    ├── claim_check_report.json  ← generation-time claim check output
    └── outputs/                 ← generated text, image concepts/prompts, metadata (Phase 1 — no image files yet)
        ├── 01_competitor_analysis_output.md
        ├── 02_audience_research_output.md
        ├── 03_pin_blueprint_output.md
        ├── generated_pin_prompts.md
        ├── approved_pin_metadata.csv
        └── 04_30_day_execution_plan.md
```

## How a job starts / resumes

- **"start a new pin job"** → agent creates `jobs/<job_id>/`, writes the id to
  `_active_job.txt`, then runs Gate 0A → Gate 0B.
- **Pinterest URLs pasted / "continue my pin job"** → agent reads
  `_active_job.txt`, loads that job's `MASTER_PROMPT.md` + `SYSTEM_PROMPT.md`
  into context, verifies the install marker, and resumes at the first missing
  artifact.

URL intake is blocked until: both prompt files exist, the marker is verified by
reading `SYSTEM_PROMPT.md` back from disk, and the user has replied exactly
`installed` (persisted to `INSTALLATION_APPROVED.json` at that moment, so later
sessions — Claude or Codex — can verify the approval without re-asking).

## Generation (after blueprint approval)

Once `BLUEPRINT_APPROVED.json` exists with `"approved": true`, run
**`prompts/00_run_job.md`** — the job-aware generation runner. It reads only
from the job files above (no re-interviewing) and writes only to
`jobs/<job_id>/outputs/`. It never writes to root `outputs/`. Phase 1
produces text, image concepts/prompts, and metadata only — no image files
(Phase 2). A claim check (`claim_check_report.json`) runs on all drafted pin
copy before anything is finalized; Type B claims must trace to `facts.json`,
and Type A content is still scanned for accidental health/weight-loss/
income/guarantee claims.
