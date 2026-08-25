# Final Student Codex Prompt — superseded

> **This file's old flow is retired (2026-07-09).** It used to ask setup
> questions and write to root `/outputs/`. That duplicated the
> `intake-classification` skill's Gate 0A/0B interviews and had no job
> isolation, Type A/B awareness, or claim checking.

The current flow is job-based and works identically in Claude Code and Codex:

1. Say **`start a new pin job`** (or **`continue my pin job`** to resume) —
   this runs the `intake-classification` skill: Gate 0A → Gate 0B → install
   checkpoint → URL intake → classification → (Type B: grounding) →
   blueprint confirmation. See `.claude/skills/intake-classification/` /
   `.agents/skills/intake-classification/` and `jobs/README.md`.
2. Once `jobs/<job_id>/BLUEPRINT_APPROVED.json` exists with
   `"approved": true`, run **`prompts/00_run_job.md`** — the job-aware
   generation runner. It reads everything from `jobs/<job_id>/` and writes
   only to `jobs/<job_id>/outputs/`. Nothing is written to root `/outputs/`.

For image inputs, put competitor images (if the student is using them) inside
the active job's own inputs, not the old root `inputs/pin_images/` folder —
see `jobs/README.md` for the current job structure.
