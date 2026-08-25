# Pinterest Recipe/Keto POC 工作流

## 项目简介

这个仓库是一个给 Codex / Claude 使用的 Pinterest Recipe/Keto 内容生成 POC。它不是独立网站，也不是独立桌面应用；主要用法是在 Codex 或 Claude 里按项目规则运行技能、读取参考图或 Pinterest URL，然后把每次执行结果写入独立的 `jobs/<job_id>/` 工作区。

当前 Recipe/Keto 工作流支持 Quick Mode：用户提供 1 张参考图 / 截图，或 1 个 Pinterest URL。系统会进行参考分析、内容分类、Blueprint、3-4 个 Pin variations、Pinterest metadata、30-day execution plan、claim check，并可选进入 Phase 2 生成 PNG 图片。

项目也包含一个 52 周 Campaign / Calendar 层，用来保存周主题、执行状态、已批准 Pin ID 和最终素材路径。它只保存执行事实，不作为创意记忆。

## 当前功能

| 功能 | 当前状态 |
|---|---|
| 单参考图 Quick Mode | 已支持 |
| 单个 Pinterest URL 模式 | 已支持 |
| Pinterest URL 返回 `403 Forbidden` 时使用 1 张匹配截图 | 已支持 |
| Stateless Job 工作流 | 已支持 |
| 52 周 Campaign / Calendar Layer | 已支持 |
| Phase 1 分析 / 报告 / Metadata | 已支持 |
| 3-4 个 Pin Variations | 已支持 |
| Claim Check | 已支持 |
| 简体中文报告输出 | 已支持 |
| Phase 2 PNG 图片生成 | 已支持 |
| 本地 image renderer / provider architecture | 已支持，默认是 `local_pillow` |

重要说明：当前 Phase 2 默认使用 `local_pillow` 本地确定性渲染器。它会基于 metadata、布局和参考图裁切生成 PNG，但这不等同于外部生成式 AI 图片模型。代码里保留了 provider 架构；如果将来配置外部 provider，需要新增对应 adapter 和环境变量。

## 当前限制

- Pinterest URL 可能返回 `403 Forbidden`，导致无法直接读取页面视觉内容。
- 目前最可靠的输入方式是附上 1 张参考图或截图。
- 外部 AI 图片 provider 可能没有配置。
- Phase 2 当前可能使用 `local_pillow` 本地确定性渲染器。
- 本地 PNG 生成不是生成式 AI 创意图片生成，效果更像模板化 Pin 渲染。
- Type B 产品 / 服务工作流不是这个 Recipe/Keto POC 的主重点；如果出现具体品牌、产品、服务、价格或商业页面，需要走更严格的 facts.json grounding。
- Phase 1 不生成最终图片文件，只生成文本、报告、metadata、图片概念和图片提示词。

## 项目目录结构

```text
campaigns/
jobs/
prompts/
tools/
tests/
assets/
```

| 目录 | 作用 |
|---|---|
| `campaigns/` | 保存明确的 campaign / calendar 状态，例如 week、theme、status、required assets、approved Pin IDs、final asset paths |
| `jobs/` | 每次执行的独立工作区，一个 Job 一个上下文 |
| `prompts/` | Pinterest 分析、受众研究、Pin 设计、执行计划等提示词 |
| `tools/` | Quick Mode、Campaign Calendar、Phase 2 图片渲染等 Python 工具 |
| `tests/` | 当前工作流的自动化测试 |
| `assets/` | 可保存已批准素材或后续发布素材 |

### `jobs/`

每次运行都应该使用独立的 `jobs/<job_id>/`。一个 Job 里的 `MASTER_PROMPT.md`、`SYSTEM_PROMPT.md`、`classification.json`、`blueprint.md`、`outputs/` 只属于这一次执行。

### `campaigns/`

`campaigns/` 保存长期计划和执行状态，例如 52 周日历、每周主题、素材需求、已完成 Job、已批准 Pin。它不是创意记忆库。

### 重要规则

Previous job outputs are artifacts, not memory.

新 Job 不应自动继承旧 Job 的 URL、截图、受众研究、Blueprint、Prompts、视觉风格或生成图片。只有用户明确提供给当前 Job 的内容，才可以作为当前上下文。

## 快速开始

### Clone

```bash
git clone https://github.com/tomorrowdie/pinterest-growth-lab-codex.git
cd pinterest-growth-lab-codex
```

### 安装依赖

当前仓库没有 `requirements.txt` 或独立安装脚本。运行测试和本地 Phase 2 图片渲染至少需要：

```bash
python -m pip install pillow pytest
```

### 推荐用法

这个项目主要通过 Codex / Claude 技能工作流使用。推荐在 Codex 中打开项目目录，然后附上参考图片并输入最短 Prompt：

```text
请用附图运行 Recipe/Keto Pinterest POC。
```

如果使用英文：

```text
Run the Recipe/Keto Pinterest skill as a POC. Photo attached.
```

## 推荐输入方式

### 最推荐

附上 1 张参考图片 / 截图，然后输入：

```text
Run the Recipe/Keto Pinterest skill as a POC. Photo attached.
```

### Alternative

提供 1 个 Pinterest URL。如果 Pinterest 返回 `403 Forbidden` 或视觉内容不足，再提供同一个 URL 对应的 1 张截图。

不需要提供 3-5 个 URL。

## 常用 Prompt 示例

### 1. 运行 Recipe/Keto POC

中文 Prompt：

```text
请用附图运行 Recipe/Keto Pinterest POC。
```

English Prompt：

```text
Run the Recipe/Keto Pinterest skill as a POC. Photo attached.
```

### 2. 仅生成分析报告

中文 Prompt：

```text
请只分析这张参考图，并输出 Recipe/Keto Pinterest POC 分析报告；暂时不要生成图片。
```

English Prompt：

```text
Analyze this reference image and produce a Recipe/Keto Pinterest POC report only. Do not generate images yet.
```

### 3. 导出简体中文报告

中文 Prompt：

```text
请运行当前 Recipe/Keto Pinterest POC，并将最终报告导出为简体中文。
```

English Prompt：

```text
Run the current Recipe/Keto Pinterest POC and export the final report in Simplified Chinese.
```

### 4. 生成 3-4 个 Pin 概念 / Prompts

中文 Prompt：

```text
请基于当前参考图生成 3-4 个 Pinterest Pin 概念和图片提示词，只输出 Phase 1 文本结果。
```

English Prompt：

```text
Generate 3-4 Pinterest Pin concepts and image prompts from the current reference image. Output Phase 1 text only.
```

### 5. 生成真实图片

中文 Prompt：

```text
请为当前已批准的 Recipe/Keto Job 运行 Phase 2，生成 PNG 图片。
```

English Prompt：

```text
Run Phase 2 for the current approved Recipe/Keto job and generate PNG images.
```

说明：当前默认图片生成方式是 `local_pillow` 本地渲染器。它会生成真实 PNG 文件，但不是外部生成式 AI 图片模型。如果需要外部 AI 生成，需要先配置或实现对应 provider。

### 6. Pinterest URL 被阻挡后继续

中文 Prompt：

```text
已附上对应截图，请继续当前 Recipe/Keto Job。
```

English Prompt：

```text
The matching screenshot is now attached. Continue the current Recipe/Keto job.
```

### 7. 批准 Blueprint 并继续

中文或英文都建议直接输入：

```text
approved
```

批准后，工作流会写入 `BLUEPRINT_APPROVED.json`，然后才可以继续生成完整 Phase 1 输出或进入 Phase 2。没有批准前，不应批量生成。

## 最短 Prompt

### 中文

```text
请用附图运行 Recipe/Keto Pinterest POC。
```

### English

```text
Run the Recipe/Keto Pinterest skill as a POC. Photo attached.
```

Quick Mode 会自动推断非关键缺失上下文，并把假设写入当前 Job 的 `QUICK_MODE_CONTEXT.json`。

## 输出文件

一个完整 Job 通常会包含：

```text
MASTER_PROMPT.md
SYSTEM_PROMPT.md
QUICK_MODE_CONTEXT.json
classification.json
blueprint.md
BLUEPRINT_APPROVED.json
claim_check_report.json
outputs/01_competitor_analysis_output.md
outputs/02_audience_research_output.md
outputs/03_pin_blueprint_output.md
outputs/generated_pin_prompts.md
outputs/approved_pin_metadata.csv
outputs/04_30_day_execution_plan.md
outputs/simplified_chinese_poc_report.md
outputs/images/PIN001.png
outputs/images/PIN002.png
outputs/images/PIN003.png
outputs/images/PIN004.png
outputs/phase2_image_manifest.csv
outputs/phase2_image_manifest.json
```

并不是每个 Job 都一定有 Phase 2 图片。只有在 Blueprint 已批准、claim check 通过，并明确运行 Phase 2 后，才会出现 `outputs/images/*.png` 和 manifest 文件。

## Keto / 健康内容安全规则

Recipe/Keto 内容属于健康与饮食相关主题，文案必须保守：

- 不做医疗声明。
- 不做治疗声明。
- 不做 detox / 排毒功效声明。
- 不承诺减重结果。
- 不保证健康结果。
- 不编造 calories、macros、营养比例、营养数字。
- 营养 / macros 数据只有在有可靠依据时才使用。
- 如果出现品牌、产品、服务、价格、课程或商业页面，需要进入 Type B grounding。

## Stateless Job 规则

```text
一个 Job = 一个独立上下文
```

新 Job 必须保持干净，不自动复用：

- previous URLs
- screenshots
- audience research
- blueprint
- prompts
- visual styles
- generated images

Campaign / calendar state 可以保存执行事实，但它不是 creative memory。

## 52 周 Calendar

项目支持持久化的 52 周 campaign / calendar 层。Calendar 可以保存：

- week
- theme
- status
- required assets
- approved Pin IDs
- final asset paths

Calendar 只负责长期执行管理，不应把旧 Job 的创意上下文注入新 Job。

## 常用本地命令

运行测试：

```bash
python -m pytest
```

运行 Phase 2 本地图片渲染示例：

```bash
python tools/run_phase2_images.py --job 20260825-keto-breakfast-poc --limit 4
```

查看 Git 状态：

```bash
git status --short --branch
```
