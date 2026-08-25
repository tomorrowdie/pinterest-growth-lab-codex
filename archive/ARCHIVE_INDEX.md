# Archive Index

Cleanup executed 2026-07-08 to prepare a clean root for Codex testing.
All items MOVED (never deleted), folder structure preserved.

## learning-docs\ (reference/learning MDs from root)

| Original path | New path | Reason |
|---|---|---|
| `INTAKE_CLASSIFICATION.md` | `archive\learning-docs\INTAKE_CLASSIFICATION.md` | John's original master spec (v1.1.1); byte-identical to the live copy at `.claude\skills\intake-classification\references\` — archived per identical-copy rule |
| `06_DEPLOY_INTAKE_SKILL.md` | `archive\learning-docs\06_DEPLOY_INTAKE_SKILL.md` | Deploy instructions from the engineering kit; deployment already completed |
| `08_HANDOVER_COWORK_PROMPT.md` | `archive\learning-docs\08_HANDOVER_COWORK_PROMPT.md` | Handover prompt for a Cowork session that already ran |
| `PROJECT_HANDOFF_REPORT.md` | `archive\learning-docs\PROJECT_HANDOFF_REPORT.md` | Human-only handoff report; not read by any tool |

## poc-2026-07\ (POC leftovers and stale outputs)

| Original path | New path | Reason |
|---|---|---|
| `pinterest\intent_schema_v1.py` | `archive\poc-2026-07\pinterest\intent_schema_v1.py` | May-2026 Pin Factory POC; referenced by nothing in the project |
| `pinterest\pin_factory_prompts_v1.md` | `archive\poc-2026-07\pinterest\pin_factory_prompts_v1.md` | May-2026 Pin Factory POC; referenced by nothing in the project |
| `pinterest\pin_factory_v1.zip` | `archive\poc-2026-07\pinterest\pin_factory_v1.zip` | May-2026 Pin Factory POC; referenced by nothing in the project |
| `outputs\52_week_pinterest_calendar.csv` | `archive\poc-2026-07\outputs-stale\52_week_pinterest_calendar.csv` | Stale demo output (2026-05-30 run); cleared so a fresh Codex test writes clean outputs |
| `outputs\approved_pin_metadata.csv` | `archive\poc-2026-07\outputs-stale\approved_pin_metadata.csv` | Stale demo output (2026-05-30 run); cleared so a fresh Codex test writes clean outputs |
| `outputs\approved_pin_metadata.md` | `archive\poc-2026-07\outputs-stale\approved_pin_metadata.md` | Stale demo output (2026-05-30 run); cleared so a fresh Codex test writes clean outputs |

## Other actions

- Root `skills\` directory: removed (was empty — nothing to move).
- `examples\keto_demo\`: KEPT in place (Codex test uses it as demo input).
- Pre-existing archive contents (`Prompt_A3_52_Week_Pinterest_Calendar_Template.md`, `generated_images_demo\`, `github_prep_20260530_102142\`, `inputs\`, `outputs\`): untouched.

## Note

The engineering kit at `D:\PycharmProjects\PythonProject\000-AI-LOOP-AND-HARNESS-ENGINEER`
still holds the pre-patch spec (v1.0, 13,447 bytes). The current spec (v1.1.1)
lives in `.claude\` and `.agents\` here, plus the archived master copy above.
Sync the kit separately if it is meant to remain the source of truth.
