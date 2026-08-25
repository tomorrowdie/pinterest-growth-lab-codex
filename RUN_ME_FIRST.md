# Run Me First

> Updated 2026-08-25: Recipe/Keto Phase 1 now defaults to Quick Mode. You can
> start a practical test with 1 Pinterest reference URL. Master/System
> interviews are optional Guided Mode, not a required blocker.

This project uses stateless job workspaces under `jobs/<job_id>/`. Job knowledge
must stay inside the active job folder. The legacy root `outputs/` folder should
not be used for new generation.

## 1. Quick Mode start

For a Recipe/Keto test, provide:

```text
start a new Recipe/Keto pin job
Topic: Keto Breakfast
Pinterest URL: https://www.pinterest.com/pin/...
Output language: English
```

What happens:

1. The agent creates `jobs/<job_id>/` and records it in `jobs/_active_job.txt`.
2. The single Pinterest URL becomes the job's reference source.
3. If Pinterest blocks useful visual analysis, the agent asks for 1 matching
   screenshot for that same URL.
4. The agent auto-generates:
   - `jobs/<job_id>/MASTER_PROMPT.md`
   - `jobs/<job_id>/SYSTEM_PROMPT.md`
   - `jobs/<job_id>/QUICK_MODE_CONTEXT.json`
5. The job continues to classification, blueprint, approval, generation runner,
   and claim check.

You do not need to reply `installed` in Quick Mode.

## 2. Guided Mode

If you want a slower setup interview, explicitly say:

```text
start a new Recipe/Keto pin job in Guided Mode
```

Guided Mode still runs the Master Prompt and System Prompt interviews. In that
mode, the agent writes `SYSTEM_PROMPT.md`, verifies the final marker line, asks
you to reply exactly `installed`, and saves
`jobs/<job_id>/INSTALLATION_APPROVED.json`.

## 3. Input rule

Recipe/Keto Phase 1 minimum:

- Required: 1 Pinterest reference URL
- Required only if blocked: 1 matching screenshot for that URL
- Recommended: topic, target audience, goal or desired action, CTA preference,
  output language
- Optional: destination URL, brand voice, ingredient limits, nutrition facts,
  visual preferences

The workflow generates 3-4 distinct pin variations from the single reference
direction. Variations should differ in headline, layout/composition, hierarchy,
CTA emphasis, and image concept.

## 4. Type A vs Type B

- Type A: informational recipes, meal ideas, tips, how-to content. These can
  proceed after blueprint approval.
- Type B: a specific product, service, brand, business, course, app, or offer.
  These require `facts.json` and grounding assets before generation.

For Recipe/Keto, claim-sensitive language still matters. Do not invent medical
benefits, guaranteed weight loss, exact macros, or nutrition numbers unless the
job provides them as facts.

## 5. Generation

After classification and blueprint approval, `prompts/00_run_job.md` writes only
inside:

```text
jobs/<job_id>/outputs/
```

Phase 1 produces:

- competitor/reference analysis
- audience analysis
- 3-4 pin concepts and copy variations
- image concepts/prompts for later Phase 2
- metadata
- planning output
- claim-check report

Phase 1 does not generate PNG files.

## 6. Troubleshooting

| Symptom | Meaning | What to do |
|---|---|---|
| Agent asks for a Pinterest URL | Quick Mode minimum input is missing | Provide 1 Pinterest reference URL |
| Agent asks for a screenshot | Pinterest blocked useful visual analysis | Provide 1 matching screenshot for the same URL |
| Agent asks for `facts.json` | The job was classified as Type B | Provide requested grounding assets or narrow the job back to informational Recipe/Keto |
| Agent will not batch-generate | Blueprint is not approved | Review `blueprint.md` and approve if acceptable |
| Files appear in root `outputs/` | Legacy output path was used | Treat it as a bug; new work belongs in `jobs/<job_id>/outputs/` |
