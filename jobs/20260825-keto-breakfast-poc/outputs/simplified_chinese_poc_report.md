# Recipe/Keto Pinterest POC 报告

任务 ID：20260825-keto-breakfast-poc  
参考图片：C:/Users/User/Downloads/8543a26ce415dd72e8e6f571bcef5f7d.jpg  
输出语言：简体中文  
阶段：Phase 1 文本、策略、图片概念与提示词；未生成最终图片文件

## 1. Intake / Classification 结果

- 模式：running_job
- 内容类型：Type A，信息型内容
- 风险层级：claim_sensitive
- 当前动作：flag_for_review
- 是否需要 facts.json：不需要，因为图片没有出现具体品牌、产品、价格、商店、服务或商业实体
- 合规结论：可以继续做信息型 Pinterest POC，但所有文案必须避免减重承诺、医疗效果、排毒、保证结果、疾病治疗、宏量营养数字和未经来源支持的营养数据

说明：参考图是一张通用的 “7-Day Keto Meal Plan” 信息图，主题是生酮餐单规划。它包含早餐、午餐、晚餐和零食栏位，属于通用饮食内容，不是某个真实产品或服务的广告。但 “keto / low carb / healthy fats” 属于健康与饮食相关表达，因此必须按 claim-sensitive 处理。

## 2. 参考图片视觉分析

图片结构：

- 竖版 Pinterest 信息图，约 2:3 比例
- 顶部主标题：“7-Day Keto Meal Plan”
- 副标题：“Easy Meals for Beginners”
- 主体是 7 天餐单表格，列为 Day、Breakfast、Lunch、Dinner、Snacks
- 底部有小型提示栏：“Drink Water / Eat Healthy Fats / Lower Carbs / Plan Ahead / Listen To Your Body”
- 结尾 CTA：“Save this before your next grocery trip!”

视觉风格：

- 主色：橄榄绿、白色、深绿色文字
- 食物色彩：牛油果绿、蛋黄黄、杏仁棕、三文鱼橙、奶酪黄
- 排版：大标题 + 表格化内容 + 食物缩略图
- 氛围：干净、初学者友好、适合收藏、偏 meal planning

可借鉴点：

- 强烈的可保存价值，用户一眼知道这是可以收藏的清单
- 7 天结构清楚，适合 Pinterest 长图
- 食物图片丰富，强化食欲和实用感
- 底部 CTA 与 grocery trip 相关，符合保存动机

需要优化点：

- 表格文字较密，手机端可读性可能下降
- 一张图包含太多餐次，信息量高但视觉负担也高
- “keto tips” 区域需要避免变成未经证实的健康建议
- 若用于正式投放，建议拆成多个更聚焦的 pin 版本

## 3. POC 推荐定位

推荐主角度：

“适合初学者收藏的 7 天 Keto 餐单灵感”

推荐目标：

- 提高保存率
- 引导用户点击查看完整餐单或食谱详情
- 测试表格型 meal plan 在 Pinterest 上的收藏表现

推荐受众：

- 想开始 keto 或 low-carb 饮食规划的 Pinterest 用户
- 忙碌但想提前安排一周餐食的人
- 偏好视觉化清单、购物清单和 meal prep 灵感的人

## 4. 安全文案方向

可用表达：

- 7 天 Keto 餐单灵感
- 适合初学者收藏
- 简单低碳餐食想法
- 一周餐单规划参考
- 保存下次购物前查看

避免表达：

- 7 天减掉多少体重
- 快速燃脂
- 治疗血糖问题
- 保证进入酮症
- 医生推荐
- 精确宏量营养比例或卡路里数字，除非后续提供可靠来源

## 5. Pin 概念建议

### 概念 1：7 天 Keto 餐单表格

标题：7 天 Keto 餐单灵感  
CTA：保存下次购物前查看  
布局：保留表格结构，但减少每格文字，突出早餐、午餐、晚餐、零食四列。  
适合测试：最接近参考图，测试收藏率。

### 概念 2：初学者 Keto Meal Plan

标题：Keto 初学者一周餐单  
CTA：保存这份清单  
布局：顶部大标题，中间 7 天列表，每天只显示 2-3 个代表餐食，底部放柔和 CTA。  
适合测试：比原图更适合手机端阅读。

### 概念 3：购物前保存版

标题：购物前先保存这份 Keto 餐单  
CTA：Save for Grocery Day  
布局：大图食物拼贴 + 简短清单 + 绿色底栏。  
适合测试：强化 grocery trip 场景，提升保存动机。

### 概念 4：Keto 餐食灵感网格

标题：简单 Keto 餐食灵感  
CTA：保存备用  
布局：2x3 或 3x3 食物图片网格，弱化完整 7 天表格，强调食物选择。  
适合测试：更轻、更适合信息流快速浏览。

## 6. Phase 2 图片生成提示词草案

竖版 Pinterest 2:3 信息图，白色背景，橄榄绿色标题栏，标题文字为 “7-Day Keto Meal Plan”，副标题 “Easy Meals for Beginners”。主体为清晰的 7 天 meal plan 表格，列包含 Breakfast、Lunch、Dinner、Snacks。使用明亮自然光的俯拍食物图片风格，包括牛油果鸡蛋、鸡肉沙拉、三文鱼芦笋、杏仁、炒蛋培根、金枪鱼沙拉、虾配西葫芦、黄瓜奶酪等。整体干净、实用、适合 Pinterest 收藏。底部 CTA：“Save before your next grocery trip”。避免任何减重承诺、医疗声明、排毒语言、营养数字、品牌 logo、产品包装。

## 7. Claim Check 摘要

本 POC 属于 Type A + claim_sensitive。检查重点是避免健康结果和饮食疗效类承诺。

- 减重承诺：未使用
- 医疗或疾病治疗声明：未使用
- 排毒声明：未使用
- 保证结果：未使用
- 宏量营养、卡路里或营养数字：未使用
- 具体品牌、产品或服务声明：未使用

结论：当前 POC 文案可以作为安全的 Phase 1 方向继续使用。正式生成图片或发布前，建议再次检查最终图中文字，确保没有新增健康结果类 claim。

## 8. 建议下一步

1. 将参考图拆成 3-4 个可测试 pin 版本，而不是只复制一张完整表格。
2. 优先测试 “7 天餐单表格” 与 “购物前保存版” 两个方向。
3. 手机端可读性优先，减少每格文字，保留食物名称和清晰 CTA。
4. 如果后续加入品牌、产品、课程或付费服务，需要重新分类为 Type B，并补充 facts.json 与真实资产。
