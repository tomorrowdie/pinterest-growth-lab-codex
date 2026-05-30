# Pinterest Growth Lab — Codex Template

Pinterest Growth Lab is a reusable student template for using Codex to build a Pinterest affiliate marketing workflow.

Students start with competitor Pinterest pins, then use Codex to analyze winning patterns, understand the audience, create pin blueprints, generate new Pinterest images inside the project, approve the images, and then create metadata and planning outputs.

## 中文说明

这是一个给学生使用的 Pinterest + Codex 模板。学生只需要准备竞品图片和对应的 Pinterest 链接，然后让 Codex 先分析爆款，再生成图片。图片必须人工确认后，才能继续生成标题、描述、hashtags、30 天计划和 52 周内容日历。

教学原则：

English: Do not design first. Reverse-engineer winning pins, generate images, approve them, then schedule.

Chinese: 不要先做图，先拆解爆款；先人工确认，再排程。

## What This Project Does

This template helps students use Codex to:

- Analyze Pinterest competitor pins
- Reverse-engineer audience insights
- Create Pinterest pin blueprints
- Generate Pinterest images directly inside the project
- Approve images before scheduling
- Create Pinterest metadata
- Create a 30-day execution plan
- Update the first 4-8 weeks of a 52-week content calendar

## Active Template Is Blank

The active student template is blank.

Students should add their own images and URLs before running Codex.

Optional demo data is stored in:

`examples/keto_demo/`

Demo data is for teachers or practice only. It should not be confused with the active template.

## Folder Structure

```text
000-pinterest/
├── inputs/
│   ├── pin_records.csv
│   └── pin_images/
├── prompts/
│   ├── 01_competitor_analysis.md
│   ├── 02_audience_research.md
│   ├── 03_pin_designer.md
│   └── 04_execution_strategy.md
├── outputs/
│   ├── generated_images/
│   │   └── README_GENERATED_IMAGES.txt
│   ├── approved_pin_metadata.csv
│   ├── approved_pin_metadata.md
│   └── 52_week_pinterest_calendar.csv
├── examples/
│   └── keto_demo/
├── archive/
├── README.md
├── RUN_ME_FIRST.md
├── FINAL_STUDENT_CODEX_PROMPT.md
└── PROJECT_HANDOFF_REPORT.md
```

## Main Folders

- `inputs/`: active student input files
- `inputs/pin_images/`: where students put competitor pin images
- `prompts/`: workflow prompts; students should not edit these files
- `outputs/`: Codex-generated reports, images, metadata, and planning files
- `outputs/generated_images/`: generated Pinterest pin images
- `examples/keto_demo/`: optional teacher demo data
- `archive/`: old development or test files

## Student Editing Rules

Students only need to edit:

1. `inputs/pin_records.csv`
2. `inputs/pin_images/`

Students should not edit files inside:

`prompts/`

## Input Rule

Core rule:

`1 image = 1 Pinterest URL = 1 pin record`

Each row in `inputs/pin_records.csv` must match one image in `inputs/pin_images/`.

Image names should use:

```text
PIN001.jpg
PIN002.jpg
PIN003.jpg
PIN004.jpg
PIN005.jpg
```

Minimum:

- 3 valid pin records
- 3 matching images
- 3 matching Pinterest URLs

Recommended:

- 5 valid pin records
- 5 matching images
- 5 matching Pinterest URLs

## Human Approval Rule

Codex must stop after image generation and ask the student to approve or revise the generated images.

Only approved images can be used for:

- Pin title
- Pin description
- Hashtags
- Target keyword
- CTA
- 30-day execution plan
- 52-week calendar

Do not generate metadata, the 30-day plan, or schedule content before image approval.

## Expected Outputs

During a full run, Codex may create or update:

- `outputs/01_competitor_analysis_output.md`
- `outputs/02_audience_research_output.md`
- `outputs/03_pin_blueprint_output.md`
- `outputs/generated_pin_prompts.md`
- `outputs/generated_images/generated_pin_01.png`
- `outputs/generated_images/generated_pin_02.png`
- `outputs/generated_images/generated_pin_03.png`
- `outputs/approved_pin_metadata.csv`
- `outputs/approved_pin_metadata.md`
- `outputs/04_30_day_execution_plan.md`
- `outputs/52_week_pinterest_calendar.csv`

Generated images are ignored by `.gitignore` so the GitHub template stays lightweight.

## Start Here

1. Read `RUN_ME_FIRST.md`
2. Add images to `inputs/pin_images/`
3. Fill URLs in `inputs/pin_records.csv`
4. Copy `FINAL_STUDENT_CODEX_PROMPT.md` into Codex
