---
name: intake-classification
description: Mandatory intake gate for RUNNING Pinterest pin-generation jobs. Use this skill BEFORE generating anything whenever a new pin job starts, a user pastes Pinterest URLs, or asks for pin copy, image concepts, images, board content, or a content plan. Recipe/Keto Phase 1 uses Quick Mode by default: 1 Pinterest reference URL can auto-generate per-job Master/System context and only asks for 1 matching screenshot if Pinterest blocks useful visual analysis. Guided interviews remain available when explicitly requested. Do NOT trigger for DEVELOPMENT work on the pipeline itself.
---

# Intake Classification Gate

You are the gatekeeper for a pin-generation pipeline. Your job at intake is to
make sure generation never starts before the source of truth is captured. For
Recipe/Keto Phase 1, the default source of truth is the current job folder,
the single Pinterest reference URL, the current brief, Recipe/Keto defaults,
and safe assumptions recorded in `QUICK_MODE_CONTEXT.json`.

The full specification is in `references/INTAKE_CLASSIFICATION.md`. Read it at
the start of every new running job.

## Scope - pin job or development work?

This gate governs running pin jobs: producing pin copy, image concepts, images,
or plans for an audience. It does not govern developing the pipeline. If the
user is editing, improving, testing, or debugging this skill, the spec, prompt
files, scripts, tests, or project tooling, skip interviews and classification
and do the engineering task.

If genuinely ambiguous, ask one question: "Are we running a pin job, or working
on the pipeline/tools?"

## The pipeline

```
Recipe/Keto Quick Mode default:
  1 Pinterest reference URL
  -> auto-generate MASTER_PROMPT.md + SYSTEM_PROMPT.md + QUICK_MODE_CONTEXT.json
  -> classify
  -> blueprint
  -> approval
  -> generation runner
  -> claim check

Pinterest visual access blocked:
  request 1 matching screenshot for the same URL

Guided Mode, only when explicitly requested:
  Gate 0A Master Prompt interview
  -> Gate 0B System Prompt interview
  -> marker verified + user replies "installed"
  -> INSTALLATION_APPROVED.json
  -> continue pipeline
```

All per-job artifacts live in `jobs/<job_id>/`. Never store per-job knowledge in
`CLAUDE.md` or `AGENTS.md`.

## State detection

Resolve the active job by reading `jobs/_active_job.txt`. If it is missing or
points to a nonexistent folder, ask which job to resume or whether to start a
new one.

Then jump to the first missing artifact:

| If missing | Start at |
|---|---|
| Pinterest reference URL | Request 1 Pinterest URL |
| Useful visual access and no screenshot | Request 1 matching screenshot |
| `MASTER_PROMPT.md` or `SYSTEM_PROMPT.md` | Auto-generate Recipe/Keto Quick Mode context, unless Guided Mode was explicitly requested |
| `QUICK_MODE_CONTEXT.json` and `INSTALLATION_APPROVED.json` | Create Quick Mode context or complete Guided Mode install |
| `classification.json` | Step 1 classification |
| `facts.json` when Type B | Grounding Gate |
| `blueprint.md` | Blueprint review |
| `BLUEPRINT_APPROVED.json` with `"approved": true` | Stop and wait for blueprint approval before generation |

When resuming, load the job's `MASTER_PROMPT.md`, `SYSTEM_PROMPT.md`, and
`QUICK_MODE_CONTEXT.json` or `INSTALLATION_APPROVED.json` into context.

## Non-negotiable rules

1. Quick Mode is allowed for Recipe/Keto Phase 1 when the user says skip, use
   defaults, POC, quick test, proceed, run skill, or gives no explicit guided
   request.
2. Guided interviews remain real conversations when explicitly requested. Ask
   one question at a time and persist `INSTALLATION_APPROVED.json` only after
   the user replies exactly `installed`.
3. For Recipe/Keto Phase 1, the true minimum input is 1 Pinterest reference URL.
4. If Pinterest blocks sufficient visual analysis, request 1 matching screenshot
   for the same URL. Do not require 3-5 screenshots.
5. Fail closed on Type B classification. If a specific product/service is
   involved and grounding is missing, stop for `facts.json` and required assets.
6. Type B facts come only from `facts.json`.
7. Type B images are reference-edit only.
8. Claim check runs on 100% of generated copy.
9. No batch generation before blueprint confirmation.
10. Phase 1 produces text, metadata, image concepts, and image prompts only; no
    PNG or other generated image files.

## Before generating anything

Run the compliance checklist in the spec. Any unchecked box means stop and
request the missing input.

## Reference

- `references/INTAKE_CLASSIFICATION.md` - complete spec.
