# Final Student Codex Prompt

Copy everything below and paste it into Codex.

```md
Please run the Pinterest Growth Lab workflow for this project.

Project path:

`C:/Users/john/PycharmProjects/PythonProject/000-pinterest/`

Read first:

1. `README.md`
2. `RUN_ME_FIRST.md`
3. All files in `/prompts/`
4. `/inputs/pin_records.csv`
5. `/inputs/pin_images/`

Do not skip validation.

## Stage 1 — Input Validation

Validate:

1. `/inputs/pin_records.csv` exists
2. `/inputs/pin_images/` exists
3. Each valid record has:
   - `pin_id`
   - `image_file`
   - `pinterest_url`
4. Each listed `image_file` exists inside `/inputs/pin_images/`
5. At least 3 valid records exist
6. Empty template rows should be ignored
7. Image-only rows without Pinterest URLs should be ignored

If fewer than 3 valid records exist, stop and show the missing checklist.

## Stage 2 — Ask Setup Questions

Before analysis, ask the student:

1. What is your niche topic?
2. What product, offer, or affiliate category do you want to promote?
3. Who is your target audience?
4. What language do you want the Markdown analysis reports in?
5. What language do you want the final image generation prompts in?
6. How many Pinterest image examples do you want to generate?
7. What is the main campaign goal?
   - Pinterest organic traffic
   - Affiliate marketing
   - Lead magnet / email capture
   - Product sales
   - Brand awareness
8. What landing page or lead magnet URL should the pins point to?
   - If not available, use placeholder: `[Landing Page URL]`

## Stage 3 — Analysis Reports

Use only valid records.

Run:

1. Competitor analysis using `/prompts/01_competitor_analysis.md`
   - Save to `/outputs/01_competitor_analysis_output.md`
2. Audience research using `/prompts/02_audience_research.md`
   - Use competitor analysis as context
   - Save to `/outputs/02_audience_research_output.md`
3. Pin blueprint using `/prompts/03_pin_designer.md`
   - Use competitor analysis and audience research as context
   - Save blueprint to `/outputs/03_pin_blueprint_output.md`
   - Save image generation prompts to `/outputs/generated_pin_prompts.md`

Markdown reports must use the student's selected report language.

Image generation prompts must use the student's selected image prompt language.

## Stage 4 — Direct Image Generation

Generate Pinterest pin images directly inside the project.

Save images into:

`/outputs/generated_images/`

Use filenames such as:

- `generated_pin_01.png`
- `generated_pin_02.png`
- `generated_pin_03.png`

or as many images as the student requested.

Image requirements:

- Vertical Pinterest format
- 2:3 ratio
- 1000 x 1500 px or equivalent
- Original design
- Inspired by competitor patterns
- Not a direct copy
- Optimized for CTR, saves, and the selected campaign goal
- Clear headline
- Strong visual hierarchy
- Strong CTA

## Stage 5 — Human Approval Checkpoint

After generating images, stop.

Ask the student:

1. Which generated images are approved?
2. Which generated images need revision?
3. What changes are needed?
   - text
   - layout
   - color
   - food image
   - CTA
   - headline
   - style

Do not generate metadata yet.

Do not create the 30-day plan yet.

Do not update the 52-week calendar yet.

Wait for student approval.

## Stage 6 — Continue After Approval Only

Only after the student approves at least one image:

1. Generate `/outputs/approved_pin_metadata.csv`
2. Generate `/outputs/approved_pin_metadata.md`
3. Use only approved images
4. Include:
   - pin title
   - pin description
   - hashtags
   - target keyword
   - CTA
   - landing page
   - campaign goal
   - posting notes

Then run `/prompts/04_execution_strategy.md`.

Save:

`/outputs/04_30_day_execution_plan.md`

Then update:

`/outputs/52_week_pinterest_calendar.csv`

Use only approved images in the planning logic.

If a full 52-week plan is too much for one run, fill the first 4-8 weeks and leave the rest as template rows.

## Final Rules

- Do not skip validation
- Do not schedule before image approval
- Do not use unapproved images
- Keep outputs inside `/outputs/`
- Do not delete source files
- Keep the project directory clean
```
