# Run Me First

Students only need to do 3 things.

## Step 1 — Add 3-5 Images

Put 3-5 Pinterest competitor images into:

`inputs/pin_images/`

Rename them:

```text
PIN001.jpg
PIN002.jpg
PIN003.jpg
PIN004.jpg
PIN005.jpg
```

中文说明：

把 3-5 张 Pinterest 竞品图放进 `inputs/pin_images/`，并改名为 `PIN001.jpg`、`PIN002.jpg` 这样的格式。

## Step 2 — Fill 3-5 Matching URLs

Open:

`inputs/pin_records.csv`

Fill the matching Pinterest URL for each image.

Rule:

`1 image = 1 Pinterest URL = 1 pin record`

Minimum:

- 3 valid records

Recommended:

- 5 valid records

中文说明：

打开 `inputs/pin_records.csv`，给每张图片填写对应的 Pinterest URL。每一张图片必须对应一条链接。

## Step 3 — Copy The Final Prompt Into Codex

Open:

`FINAL_STUDENT_CODEX_PROMPT.md`

Copy the full prompt and paste it into Codex.

Codex will:

1. Validate your records
2. Ask setup questions
3. Generate reports
4. Generate Pinterest images
5. Stop for image approval
6. Continue only after approval

中文说明：

打开 `FINAL_STUDENT_CODEX_PROMPT.md`，复制里面的完整提示词，粘贴到 Codex。Codex 会先检查输入，再提问，然后生成报告和图片。图片必须经过你确认后，才会继续生成 metadata、30 天计划和 52 周日历。

## Workflow

```text
Add images + URLs
↓
Run Codex
↓
Validate records
↓
Answer setup questions
↓
Generate reports
↓
Generate Pinterest images
↓
Approve images
↓
Generate title, description, hashtags
↓
Create 30-day plan
↓
Update 52-week calendar
```
