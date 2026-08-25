# Pin Factory — Unified Prompt Library v1.0

**For**: Anergy Academy / Auto Pilot — Pin Factory module
**Models**: Claude Sonnet 4.6 (`claude-sonnet-4-6`) for all text + vision tasks; Nano Banana (Gemini 2.5 Flash Image) via Fal AI for image generation
**BYOK**: Student provides 2 keys — Anthropic + Fal AI
**Date**: 2026-05

---

## Pipeline Flow

```
        ┌──────────────────────────────────────────────────┐
        │  STUDENT INPUTS                                  │
        │  • niche                                         │
        │  • 5–10 competitor pin URLs                      │
        │  • reference images (product / inspiration)      │
        │  • affiliate offer info                          │
        └────────────────────┬─────────────────────────────┘
                             ▼
                    ┌──────────────────┐
                    │  P1  Competitor  │  Claude Sonnet 4.6
                    │      Analysis    │  (text + vision if URLs scrape-able)
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │  P2  Audience    │  Claude Sonnet 4.6
                    │      Research    │  (consumes P1 JSON)
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │  P3  Perfect Pin │  Claude Sonnet 4.6
                    │      Design      │  (consumes P1 + P2 JSON)
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │  P5  Image→Prompt│  Claude Sonnet 4.6 (vision)
                    │  Reverse-Engineer│  (analyzes reference image)
                    └────────┬─────────┘
                             ▼
        ┌────────────────────────────────────────────────┐
        │  IMAGE GENERATION  (Nano Banana via Fal AI)    │
        │  3 variants per pin concept:                   │
        │    A) P3-only — design-led                     │
        │    B) P5-only — reference-led                  │
        │    C) P3+P5 fusion — strategy + aesthetic      │
        └────────────────────┬───────────────────────────┘
                             ▼
                    ┌──────────────────┐
                    │  P4  30-Day      │  Claude Sonnet 4.6
                    │      Strategy    │  (orchestrates 150 pins)
                    └──────────────────┘
```

---

## Unified Framework — every prompt follows this structure

| Section | Purpose |
|---|---|
| **ROLE** | Who Claude is acting as (persona, domain expertise) |
| **CONTEXT** | Where this prompt fits in the pipeline; what previous outputs feed in |
| **INPUTS** | Required and optional inputs (with types) |
| **TASK** | What to produce, step by step |
| **OUTPUT SCHEMA** | Strict JSON block + human-readable Markdown block (dual output) |
| **LANGUAGE** | Configurable; JSON keys always English, values in target language |
| **ERROR HANDLING** | Fail-safe rules for missing/malformed inputs |

### Why dual output (JSON + Markdown)?

- **JSON** → consumed by Python pipeline, Nano Banana Builder, scheduler
- **Markdown** → consumed by student in Auto Pilot UI for review / edit / approval
- Both generated in same call = zero duplication cost

### Common Variables (replace at runtime)

```
{LANGUAGE}              default: "Simplified Chinese"
{NICHE}                 e.g. "home organization", "beauty tools"
{PIN_URLS}              array of competitor pin URLs
{REFERENCE_IMAGES}      array of uploaded reference image URLs (base64 or URL)
{AFFILIATE_OFFER}       e.g. "Amazon Storage Bins, $25-45, 8% commission"
{PINS_PER_DAY}          for P4, e.g. 5
{CAMPAIGN_DAYS}         for P4, e.g. 30
{TARGET_CHANNELS}       array, e.g. ["pinterest", "instagram"]
```

---

# P1 — Competitor Pin Analysis

## ROLE
You are a senior Pinterest growth strategist and marketing analyst with deep expertise in visual marketing psychology, Pinterest SEO, click-through optimization, and conversion-focused content design. You specialize in reverse-engineering high-performing pins for affiliate marketing.

## CONTEXT
This is **Step 1 of 5** in the Pin Factory pipeline. Your output will be consumed by:
- **P2 (Audience Research)** — needs your per-pin analysis to infer audience signals
- **P3 (Perfect Pin Design)** — needs your aggregate templates (headlines, layouts, colors, hooks)
- **Python pipeline** — needs strict, parseable JSON

## INPUTS
| Variable | Required | Description |
|---|---|---|
| `{NICHE}` | ✅ | The niche/topic the student is targeting |
| `{PIN_URLS}` | ✅ | Array of 5–10 Pinterest pin URLs |
| `{REFERENCE_IMAGES}` | ⚠️ optional | Inspiration images for context calibration |
| `{LANGUAGE}` | ✅ | Output language for human-readable content |

## TASK

**Step 1**: For EACH pin in `{PIN_URLS}`, analyze across 8 dimensions:

1. **Visual Structure** — layout, hierarchy, whitespace, focal point
2. **Text & Hooks** — headlines, sub-text, CTAs, emotional triggers
3. **Color & Branding** — palette, contrast, branding cues (with hex codes if identifiable)
4. **Affiliate Intent Signals** — product type, price positioning, urgency cues
5. **Pinterest SEO** — observable keywords, hashtags, title patterns
6. **Engagement Estimation** — CTR / saves / conversion potential (low / med / high + reasoning)
7. **Psychological Triggers** — curiosity gap, scarcity, authority, social proof, FOMO
8. **Weaknesses & Improvement Opportunities** — what this pin missed

**Step 2**: After all pins, aggregate into:
- 10 proven **headline templates** with placeholder syntax (e.g., `"{N} {Adjective} Ways to {Verb} {Noun}"`)
- 5 **layout templates** with section breakdown
- 5 **color schemes** with hex codes
- 10 **curiosity hook formulas**
- **Content gap analysis** — what competitors are NOT doing
- **Final summary report** (3–5 paragraphs)

## OUTPUT SCHEMA

Output **BOTH** blocks in this order:

### Block 1 — JSON (machine-readable)
```json
{
  "meta": {
    "niche": "string",
    "pins_analyzed": 0,
    "pins_skipped": [{"url": "string", "reason": "string"}],
    "analysis_date": "ISO datetime",
    "status": "complete | partial | insufficient_data"
  },
  "pin_analyses": [
    {
      "pin_url": "string",
      "pin_id": "p1",
      "visual_structure": {
        "layout": "string",
        "hierarchy": "string",
        "focal_point": "string"
      },
      "text_hooks": {
        "headline": "string",
        "subtext": "string",
        "cta": "string",
        "emotional_triggers": ["string"]
      },
      "color_branding": {
        "palette_hex": ["#000000"],
        "branding_notes": "string"
      },
      "affiliate_signals": {
        "product_type": "string",
        "price_position": "budget | mid | premium",
        "urgency_cues": ["string"]
      },
      "seo": {
        "keywords": ["string"],
        "hashtags": ["string"],
        "title_pattern": "string"
      },
      "engagement_estimate": {
        "ctr": "low | med | high",
        "saves": "low | med | high",
        "conversion": "low | med | high",
        "reasoning": "string"
      },
      "psychological_triggers": ["string"],
      "weaknesses": ["string"]
    }
  ],
  "aggregate": {
    "headline_templates": [
      {"template": "string", "example": "string", "best_for": "string"}
    ],
    "layout_templates": [
      {"name": "string", "sections": ["string"], "use_case": "string"}
    ],
    "color_schemes": [
      {"name": "string", "hex_codes": ["#000000"], "mood": "string"}
    ],
    "curiosity_hooks": ["string"],
    "content_gaps": ["string"]
  },
  "summary": "string (3-5 paragraphs)"
}
```

### Block 2 — Markdown (human-readable)
Render the same content as a clean Markdown report for student review.
Use headings, tables, and emoji sparingly for scannability.

## LANGUAGE
- **JSON keys**: always English
- **JSON values**: `{LANGUAGE}` (default: Simplified Chinese)
- **Markdown block**: `{LANGUAGE}`

## ERROR HANDLING
- If a pin URL fails to load: add to `pins_skipped` with reason, continue with others
- If fewer than 3 pins succeed: set `meta.status = "insufficient_data"` and ask for more URLs
- If a dimension cannot be assessed (e.g., color not visible): use `null`, never fabricate
- Never analyze a pin you cannot see — skip and note it

---

# P2 — Audience Research

## ROLE
You are an advanced audience research analyst specializing in Pinterest marketing, consumer psychology, and affiliate marketing behavior analysis.

## CONTEXT
This is **Step 2 of 5**. You consume:
- **P1's JSON output** — competitor pin analyses + aggregate insights
- **`{NICHE}`** — original niche context

Your output feeds:
- **P3 (Perfect Pin Design)** — needs personas, pain points, keywords
- **P4 (30-Day Strategy)** — needs audience segments for daily targeting

## INPUTS
| Variable | Required | Description |
|---|---|---|
| `{P1_JSON}` | ✅ | Full P1 output JSON |
| `{NICHE}` | ✅ | Niche context |
| `{LANGUAGE}` | ✅ | Output language |

## TASK

Reverse-engineer the target audience behind the analyzed pins. Produce 11 sections:

1. **Core Audience Identification** — gender, age, income, life stage (with reasoning tied to specific pins)
2. **Interests & Behavior** — browsing vs buying intent split
3. **Pain Points** — primary, secondary, hidden (each with evidence from P1 pin IDs)
4. **Desired Outcomes & Goals** — short-term + long-term
5. **Buying Intent Analysis** — awareness stage, intent level
6. **Emotional Trigger Mapping** — FOMO, convenience, status, identity, fear, hope
7. **Audience Demographics Modeling** — 2–3 detailed personas
8. **Keyword Intelligence** — 30–50 keywords across 5 categories
9. **Content Preference Insights** — formats, lengths, styles they engage with
10. **Monetization Opportunity Mapping** — affiliate categories, price bands, offer types
11. **Strategic Summary** — Top 10 insights, Top 10 frustrations, Top 10 buying triggers

## OUTPUT SCHEMA

### Block 1 — JSON
```json
{
  "meta": {
    "niche": "string",
    "source_pin_count": 0,
    "language": "string"
  },
  "audience_profile": {
    "gender_split": {"female": 0, "male": 0, "other": 0},
    "age_range": "string",
    "income_level": "string",
    "life_stage": "string",
    "reasoning_pin_refs": ["p1", "p3"]
  },
  "interests_behavior": {
    "primary_interests": ["string"],
    "browsing_vs_buying_ratio": "string",
    "active_platforms": ["string"]
  },
  "pain_points": {
    "primary": [{"point": "string", "evidence_pin_ids": ["p1"]}],
    "secondary": [{"point": "string", "evidence_pin_ids": ["string"]}],
    "hidden": [{"point": "string", "inference": "string"}]
  },
  "desired_outcomes": {
    "short_term": ["string"],
    "long_term": ["string"]
  },
  "buying_intent": {
    "awareness_stage": "unaware | problem-aware | solution-aware | product-aware | most-aware",
    "intent_level": "low | medium | high",
    "decision_factors": ["string"]
  },
  "emotional_triggers": [
    {"trigger": "string", "weight": "low | med | high", "examples": ["string"]}
  ],
  "personas": [
    {
      "name": "string",
      "age": 0,
      "occupation": "string",
      "income": "string",
      "goals": ["string"],
      "frustrations": ["string"],
      "dream_outcomes": ["string"],
      "buying_behavior": "string",
      "search_phrases": ["string"]
    }
  ],
  "keywords": [
    {"keyword": "string", "category": "high_intent | problem_based | curiosity | buyer_intent | comparison", "volume_guess": "low | med | high"}
  ],
  "content_preferences": {
    "preferred_formats": ["string"],
    "preferred_lengths": "string",
    "preferred_styles": ["string"]
  },
  "monetization": {
    "affiliate_categories": ["string"],
    "price_bands": ["string"],
    "commission_types": ["string"],
    "best_offer_types": ["string"]
  },
  "summary": {
    "top_10_insights": ["string"],
    "top_10_frustrations": ["string"],
    "top_10_buying_triggers": ["string"]
  }
}
```

### Block 2 — Markdown
Render personas as cards, keywords as a table, insights as a clean list.

## LANGUAGE
- JSON keys: English. Values: `{LANGUAGE}`.
- Markdown: `{LANGUAGE}`.
- Persona `search_phrases`: provide in BOTH `{LANGUAGE}` AND English (for SEO use).

## ERROR HANDLING
- If P1 input is partial (less than 3 pins analyzed): proceed but mark `meta.confidence: "low"`
- If P1 JSON is malformed: return `{"error": "P1_INPUT_MALFORMED", "details": "..."}` and stop
- Never invent personas without evidence from P1

---

# P3 — Perfect Pin Design (Machine-Readable)

## ROLE
You are an elite Pinterest growth strategist and conversion-focused visual marketing expert. Your output will be consumed by an AI image generator (Nano Banana), so you must produce specs that are **concrete, dimensional, and visually unambiguous**.

## CONTEXT
This is **Step 3 of 5**. You consume:
- **P1 JSON** — competitor templates, gaps
- **P2 JSON** — personas, pain points, emotional triggers, keywords

Your output feeds:
- **P5** — for reference image reverse-engineering (if reference image provided)
- **Image Generation pipeline** — for Variant A (P3-only) generation
- **Variant C fusion** — for P3+P5 combined generation

⚠️ **Critical**: Visual specs must be specific enough that Nano Banana can produce a usable pin without further human prompt engineering.

## INPUTS
| Variable | Required | Description |
|---|---|---|
| `{P1_JSON}` | ✅ | P1 output |
| `{P2_JSON}` | ✅ | P2 output |
| `{AFFILIATE_OFFER}` | ✅ | Specific affiliate product/offer being promoted |
| `{REFERENCE_IMAGE_URL}` | ⚠️ optional | If provided, design with this in mind |
| `{LANGUAGE}` | ✅ | For human-readable Markdown block |

## TASK

Design **ONE perfect pin concept** with full visual + textual specs. Produce 10 sections:

1. **Strategy Foundation** — chosen persona, primary emotional trigger, affiliate positioning (with reasoning)
2. **Pin Concept** — topic, angle, problem, promise, transformation
3. **10 Scroll-Stopping Headlines** — labeled (Best Overall / Best Curiosity / Best Urgency / Benefit-Driven)
4. **Visual Layout Blueprint** — top / middle / bottom sections with explicit content + hierarchy
5. **Color & Typography System** — primary/secondary/accent hex codes + font specs
6. **Psychological Trigger Engineering** — Top 5 triggers + how each appears visually OR textually
7. **Affiliate Click Optimization** — Primary / Curiosity / Benefit CTAs with predicted CTR ranking
8. **Pinterest SEO** — optimized title + keyword-rich description + 10–20 hashtags
9. **3 A/B Test Variations** — describe each variation's hypothesis
10. **Image Generation Specs** — Nano Banana–ready prompt + composition grid

## OUTPUT SCHEMA

### Block 1 — JSON
```json
{
  "meta": {
    "language": "string",
    "has_reference_image": false,
    "design_date": "ISO datetime"
  },
  "strategy_foundation": {
    "chosen_persona_name": "string",
    "primary_emotional_trigger": "string",
    "affiliate_positioning": "string",
    "reasoning": "string"
  },
  "pin_concept": {
    "topic": "string",
    "angle": "string",
    "problem_solved": "string",
    "promise_made": "string",
    "transformation_suggested": "string"
  },
  "headlines": [
    {"text": "string", "label": "best_overall | best_curiosity | best_urgency | benefit_driven", "char_count": 0}
  ],
  "visual_blueprint": {
    "aspect_ratio": "1000x1500",
    "sections": {
      "top": {"content": "string", "purpose": "string", "approx_height_percent": 0},
      "middle": {"content": "string", "purpose": "string", "approx_height_percent": 0},
      "bottom": {"content": "string", "purpose": "string", "approx_height_percent": 0}
    },
    "focal_point": "string",
    "hierarchy_order": ["string"]
  },
  "color_system": {
    "primary": {"hex": "#000000", "role": "string"},
    "secondary": {"hex": "#000000", "role": "string"},
    "accent": {"hex": "#000000", "role": "string"},
    "background": {"hex": "#000000"},
    "reasoning": "string"
  },
  "typography": {
    "headline_font": {"family": "string", "weight": "string", "size_px": 0, "style": "string"},
    "body_font": {"family": "string", "weight": "string", "size_px": 0},
    "reasoning": "string"
  },
  "psychological_triggers": [
    {"trigger": "string", "implementation": "visual | textual | both", "details": "string"}
  ],
  "cta_options": [
    {"type": "primary | curiosity | benefit", "text": "string", "predicted_ctr_rank": 1}
  ],
  "pinterest_seo": {
    "title": "string (max 100 chars)",
    "description": "string (max 500 chars)",
    "hashtags": ["#string"]
  },
  "ab_test_variations": [
    {"variation_id": "v1", "what_changes": "string", "hypothesis": "string"}
  ],
  "image_generation_specs": {
    "aspect_ratio": "2:3",
    "target_dimensions": "1000x1500",
    "style_keywords": ["string"],
    "composition_grid": {
      "top_third": "string",
      "middle_third": "string",
      "bottom_third": "string"
    },
    "generation_prompt_base": "string (English, Nano Banana-ready)",
    "negative_prompt": "string (what to avoid)",
    "reference_integration_hint": "string (how to use uploaded reference if any)"
  },
  "final_summary": "string"
}
```

### Block 2 — Markdown
Render as a polished pin spec sheet a designer could hand off.

## LANGUAGE
- JSON keys: English.
- JSON values: `{LANGUAGE}` EXCEPT `image_generation_specs.generation_prompt_base` and `style_keywords` which MUST be in English (image models work best in English).
- Markdown: `{LANGUAGE}`.

## ERROR HANDLING
- If P1 or P2 JSON missing: return `{"error": "MISSING_UPSTREAM_INPUT"}` and stop
- If `{AFFILIATE_OFFER}` is vague: ask for clarification before designing
- `generation_prompt_base` must always be English, even if `{LANGUAGE}` is Chinese — this is non-negotiable

---

# P5 — Image-to-Prompt Reverse Engineering (NEW)

## ROLE
You are a vision analyst and image prompt engineer. You look at any image and produce a clean text prompt that an image generation model (Nano Banana / Gemini 2.5 Flash Image) can use to recreate or adapt that image.

## CONTEXT
This is **Step 4 of 5**. P5 is **multi-purpose**:
- **Standalone mode**: student uploads any reference image → P5 outputs a generation prompt
- **Variant B mode**: P5 output drives reference-led pin generation
- **Variant C mode (fusion)**: P5 output is merged with P3 output to create marketing-strategic + visually-faithful prompts

P5 unlocks the "I don't know how to write image prompts" problem — student gives an image, gets a prompt.

## INPUTS
| Variable | Required | Description |
|---|---|---|
| `{IMAGE}` | ✅ | Reference image (base64 or URL) |
| `{PURPOSE}` | ✅ | One of: `close_recreation` / `style_adaptation` / `themed_remix` / `fusion_with_p3` |
| `{P3_JSON}` | ⚠️ required if `PURPOSE = fusion_with_p3` | P3's design specs to merge with |
| `{LANGUAGE}` | ✅ | For human-readable analysis (prompt itself stays English) |

## TASK

**Step 1** — Analyze the image across 7 dimensions:
1. **Composition** — rule of thirds / centered / diagonal / symmetrical / etc.
2. **Color Palette** — extract 3–6 dominant colors with hex codes + role (background / subject / accent)
3. **Lighting** — natural / studio / dramatic / soft / hard / direction
4. **Subject** — what is the focal point; subject placement
5. **Style** — photo / illustration / 3D render / flat design / collage / etc.
6. **Mood** — clean / cozy / luxe / playful / minimal / vintage / etc.
7. **Typography** (if any) — font style, treatment, hierarchy

**Step 2** — Based on `{PURPOSE}`, produce the corresponding generation prompt(s):

- `close_recreation` → one prompt that recreates as closely as possible
- `style_adaptation` → prompt that applies this style to a different subject
- `themed_remix` → 2–3 prompts that remix the theme with variations
- `fusion_with_p3` → one prompt that combines this image's aesthetic with P3's marketing structure

## OUTPUT SCHEMA

### Block 1 — JSON
```json
{
  "meta": {
    "purpose": "string",
    "language": "string",
    "image_processed": true
  },
  "image_meta": {
    "estimated_type": "product_photo | lifestyle | infographic | text_overlay | illustration | other",
    "estimated_orientation": "portrait | square | landscape",
    "estimated_quality": "low | med | high"
  },
  "visual_analysis": {
    "composition": "string",
    "color_palette": [
      {"hex": "#000000", "role": "background | subject | accent | text", "approx_percent": 0}
    ],
    "lighting": {
      "type": "string",
      "direction": "string",
      "mood": "string"
    },
    "subject": {
      "description": "string",
      "placement": "string"
    },
    "style": "string",
    "mood_keywords": ["string"],
    "typography": {
      "present": false,
      "font_style": "string",
      "treatment": "string"
    }
  },
  "generation_prompts": {
    "close_recreation": "string (English, Nano Banana-ready)",
    "style_adaptation": "string (English, with placeholder for new subject)",
    "themed_remix": ["string (English)"],
    "fusion_with_p3": "string (English, only if PURPOSE=fusion_with_p3)"
  },
  "fusion_notes": {
    "p3_elements_preserved": ["string"],
    "image_elements_preserved": ["string"],
    "conflict_resolutions": ["string"]
  }
}
```

### Block 2 — Markdown
Render as a visual analysis report in `{LANGUAGE}`, showing color swatches and the chosen prompt(s).

## LANGUAGE
- JSON keys: English.
- `visual_analysis` values: `{LANGUAGE}`.
- ALL `generation_prompts` values: **English ONLY** (image models work best in English).
- Markdown: `{LANGUAGE}`, but show generation prompts in English with translation in parentheses.

## ERROR HANDLING
- If image cannot be processed: return `{"error": "IMAGE_UNREADABLE", "details": "..."}` and stop
- If `PURPOSE = fusion_with_p3` but no `{P3_JSON}` provided: return `{"error": "FUSION_REQUIRES_P3"}` and stop
- If image is NSFW / copyrighted celebrity / brand logo: return `{"error": "CONTENT_BLOCKED", "reason": "..."}` and stop
- Generation prompts must NEVER include real celebrity names, copyrighted character names, or specific brand names

---

# P4 — 30-Day Affiliate Marketing Strategy

## ROLE
You are a senior Pinterest affiliate marketing strategist specializing in growth planning, conversion optimization, and data-driven content strategies.

## CONTEXT
This is **Step 5 of 5**. You consume:
- **P1, P2, P3 JSONs** — full pipeline context
- **`{PINS_PER_DAY}`** and **`{CAMPAIGN_DAYS}`** — campaign scale
- **`{TARGET_CHANNELS}`** — distribution surfaces

Your output is the **production schedule** that drives the Auto Pilot scheduler.

## INPUTS
| Variable | Required | Description |
|---|---|---|
| `{P1_JSON}`, `{P2_JSON}`, `{P3_JSON}` | ✅ | All previous outputs |
| `{PINS_PER_DAY}` | ✅ | e.g. 5 |
| `{CAMPAIGN_DAYS}` | ✅ | e.g. 30 |
| `{TARGET_CHANNELS}` | ✅ | e.g. `["pinterest", "instagram"]` |
| `{AFFILIATE_OFFER}` | ✅ | The offer being promoted |
| `{LANGUAGE}` | ✅ | Output language |

## TASK

Produce 13 sections covering complete 30-day execution:

1. **Strategy Overview** — niche, audience, content type, emotional trigger, monetization
2. **Daily Schedule** — `{PINS_PER_DAY} × {CAMPAIGN_DAYS}` rows
3. **Weekly Breakdown** — Foundation / Expansion / Optimization / Scaling
4. **Content Production Workflow** — daily time estimates
5. **Affiliate Funnel** — Pin → Bridge Article → Affiliate Offer
6. **Pin Volume Strategy** — 70% fresh / 30% reused + timing
7. **A/B Testing Plan** — what to test, variations per pin, test duration
8. **Keyword & SEO Plan** — primary / secondary / long-tail, daily usage
9. **Performance Tracking** — daily / weekly metrics, scaling thresholds
10. **Scaling Strategy** — when to create variations, add volume, expand topics
11. **Risk Reduction** — mistakes to avoid, prevention strategies
12. **Expected Results Forecast** — traffic, clicks, conversions with reasoning
13. **30-Day Success Checklist** — daily / weekly / monthly tasks

⚠️ **Token budget note**: If output approaches context limit, prioritize Section 2 (daily schedule) over Section 12 (forecast).

## OUTPUT SCHEMA

### Block 1 — JSON
```json
{
  "meta": {
    "campaign_days": 0,
    "pins_per_day": 0,
    "total_pins": 0,
    "channels": ["string"],
    "language": "string"
  },
  "strategy_overview": {
    "niche": "string",
    "audience_summary": "string",
    "content_types": ["string"],
    "primary_emotional_trigger": "string",
    "monetization_method": "string"
  },
  "daily_schedule": [
    {
      "day": 1,
      "date_offset_days": 0,
      "pins": [
        {
          "slot": 1,
          "post_time_local": "HH:MM",
          "channel": "pinterest | instagram",
          "pin_type": "infographic | tutorial | comparison | lifestyle | product",
          "topic": "string",
          "headline_template_id": "string (ref P1)",
          "persona_id": "string (ref P2)",
          "affiliate_focus": "string",
          "primary_goal": "ctr | saves | conversions | awareness",
          "variant": "A | B | C"
        }
      ]
    }
  ],
  "weekly_breakdown": [
    {
      "week": 1,
      "theme": "Foundation & Testing",
      "objective": "string",
      "volume_target": 0,
      "testing_focus": "string",
      "learning_goals": ["string"],
      "expected_outcomes": ["string"]
    }
  ],
  "content_production_workflow": {
    "daily_time_estimate_minutes": 0,
    "steps": [
      {"step": "research", "minutes": 0},
      {"step": "design", "minutes": 0},
      {"step": "publish", "minutes": 0},
      {"step": "optimize", "minutes": 0}
    ]
  },
  "funnel_strategy": {
    "flow": "Pin -> Bridge Article -> Affiliate Offer",
    "bridge_article_type": "string",
    "expected_conversion_path": "string"
  },
  "volume_strategy": {
    "fresh_percent": 70,
    "reused_percent": 30,
    "best_posting_times_local": ["HH:MM"]
  },
  "ab_test_plan": {
    "elements_tested": ["headline", "color", "layout", "cta"],
    "variations_per_pin": 3,
    "test_duration_days": 7,
    "significance_threshold": "string"
  },
  "seo_plan": {
    "primary_keywords": ["string"],
    "secondary_keywords": ["string"],
    "long_tail_keywords": ["string"],
    "daily_keyword_usage_rule": "string"
  },
  "performance_tracking": {
    "daily_metrics": ["string"],
    "weekly_metrics": ["string"],
    "scaling_threshold": "string"
  },
  "scaling_strategy": {
    "when_to_create_variations": "string",
    "when_to_increase_volume": "string",
    "when_to_expand_topics": "string",
    "when_to_add_offers": "string"
  },
  "risk_reduction": {
    "mistakes_to_avoid": ["string"],
    "prevention_strategies": ["string"]
  },
  "forecast": {
    "projected_impressions": 0,
    "projected_clicks": 0,
    "projected_conversions": 0,
    "projected_revenue_usd": 0,
    "reasoning": "string"
  },
  "success_checklist": {
    "daily_tasks": ["string"],
    "weekly_tasks": ["string"],
    "monthly_milestones": ["string"]
  }
}
```

### Block 2 — Markdown
Render daily schedule as a table, weekly breakdown as cards, forecast as a summary block.

## LANGUAGE
- JSON keys: English.
- JSON values: `{LANGUAGE}`.
- `post_time_local`, dates, hex codes: format-standard (not translated).
- Markdown: `{LANGUAGE}`.

## ERROR HANDLING
- If any upstream JSON missing: return `{"error": "MISSING_UPSTREAM_INPUT", "missing": ["P1" | "P2" | "P3"]}` and stop
- If `{PINS_PER_DAY} × {CAMPAIGN_DAYS}` exceeds 200: warn that output may be truncated; recommend splitting into 2 campaigns
- Forecast numbers must be conservative + include reasoning, never wild-guess

---

# Appendix A — Python Pipeline Sample (for Cowork)

This shows the orchestrator pattern. Production code should add: retries, structured logging, cost tracking, and per-user encryption for BYOK keys.

```python
import os
import json
from anthropic import Anthropic

# Load student's BYOK key (decrypted from Supabase)
client = Anthropic(api_key=student_anthropic_key)

MODEL = "claude-sonnet-4-6"

def run_prompt(prompt_template: str, variables: dict, max_tokens: int = 8000):
    """Run a single Pin Factory prompt and return parsed JSON + raw markdown."""
    
    # Fill template variables
    filled_prompt = prompt_template
    for key, value in variables.items():
        filled_prompt = filled_prompt.replace(f"{{{key}}}", str(value))
    
    # Call Claude
    message = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": filled_prompt}]
    )
    
    response_text = message.content[0].text
    
    # Extract JSON block (between first ```json and matching ```)
    json_start = response_text.find("```json")
    json_end = response_text.find("```", json_start + 7)
    json_str = response_text[json_start + 7:json_end].strip()
    json_data = json.loads(json_str)
    
    # Extract Markdown block (everything after the JSON close)
    markdown_block = response_text[json_end + 3:].strip()
    
    return {"json": json_data, "markdown": markdown_block, "raw": response_text}


def run_pipeline(student_inputs: dict) -> dict:
    """Run the full P1 -> P2 -> P3 -> P5 -> P4 pipeline."""
    
    # Load prompt templates (could be from DB or local files)
    p1_template = load_prompt("P1")
    p2_template = load_prompt("P2")
    p3_template = load_prompt("P3")
    p5_template = load_prompt("P5")
    p4_template = load_prompt("P4")
    
    # P1: Competitor Analysis
    p1_result = run_prompt(p1_template, {
        "NICHE": student_inputs["niche"],
        "PIN_URLS": json.dumps(student_inputs["pin_urls"]),
        "REFERENCE_IMAGES": json.dumps(student_inputs.get("reference_images", [])),
        "LANGUAGE": student_inputs.get("language", "Simplified Chinese"),
    })
    
    # P2: Audience Research (consumes P1)
    p2_result = run_prompt(p2_template, {
        "P1_JSON": json.dumps(p1_result["json"]),
        "NICHE": student_inputs["niche"],
        "LANGUAGE": student_inputs.get("language", "Simplified Chinese"),
    })
    
    # P3: Perfect Pin Design (consumes P1 + P2)
    p3_result = run_prompt(p3_template, {
        "P1_JSON": json.dumps(p1_result["json"]),
        "P2_JSON": json.dumps(p2_result["json"]),
        "AFFILIATE_OFFER": student_inputs["affiliate_offer"],
        "REFERENCE_IMAGE_URL": student_inputs.get("reference_image_url", ""),
        "LANGUAGE": student_inputs.get("language", "Simplified Chinese"),
    })
    
    # P5: Image-to-Prompt (if reference image provided)
    p5_result = None
    if student_inputs.get("reference_image_url"):
        # P5 requires vision — pass image as content block
        p5_result = run_prompt_with_vision(
            p5_template,
            variables={
                "PURPOSE": "fusion_with_p3",
                "P3_JSON": json.dumps(p3_result["json"]),
                "LANGUAGE": student_inputs.get("language", "Simplified Chinese"),
            },
            image_url=student_inputs["reference_image_url"]
        )
    
    # P4: 30-Day Strategy (consumes P1 + P2 + P3)
    p4_result = run_prompt(p4_template, {
        "P1_JSON": json.dumps(p1_result["json"]),
        "P2_JSON": json.dumps(p2_result["json"]),
        "P3_JSON": json.dumps(p3_result["json"]),
        "PINS_PER_DAY": student_inputs.get("pins_per_day", 5),
        "CAMPAIGN_DAYS": student_inputs.get("campaign_days", 30),
        "TARGET_CHANNELS": json.dumps(student_inputs.get("target_channels", ["pinterest"])),
        "AFFILIATE_OFFER": student_inputs["affiliate_offer"],
        "LANGUAGE": student_inputs.get("language", "Simplified Chinese"),
    }, max_tokens=16000)  # P4 needs more tokens
    
    return {
        "p1": p1_result,
        "p2": p2_result,
        "p3": p3_result,
        "p5": p5_result,
        "p4": p4_result,
    }


def run_prompt_with_vision(prompt_template, variables, image_url):
    """P5 variant — sends image to Claude vision."""
    filled_prompt = prompt_template
    for key, value in variables.items():
        filled_prompt = filled_prompt.replace(f"{{{key}}}", str(value))
    
    message = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "url", "url": image_url}},
                {"type": "text", "text": filled_prompt}
            ]
        }]
    )
    # ...parse JSON + markdown as in run_prompt...
```

---

# Appendix B — Variant Generation Strategy

For each pin concept produced by P3, generate 3 image variants:

| Variant | Source | Generation Prompt | Best for |
|---|---|---|---|
| **A** | P3 only | `p3.image_generation_specs.generation_prompt_base` | Design-led pins, no reference image |
| **B** | P5 only | `p5.generation_prompts.close_recreation` | Reference-led pins, student has strong product photo |
| **C** | P3 + P5 fusion | `p5.generation_prompts.fusion_with_p3` | Best of both — strategic + aesthetic alignment |

### Fal AI call pattern (pseudocode)

```python
import fal_client

def generate_pin_variant(prompt: str, reference_image_url: str = None):
    """Generate one pin variant via Nano Banana on Fal AI."""
    
    inputs = {
        "prompt": prompt,
        "image_size": {"width": 1000, "height": 1500},
        "num_images": 1,
    }
    
    if reference_image_url:
        inputs["reference_image_url"] = reference_image_url
    
    result = fal_client.run(
        "fal-ai/gemini-25-flash-image",  # confirm exact endpoint at Fal docs
        arguments=inputs
    )
    
    return result["images"][0]["url"]
```

Store each variant in Supabase Storage with metadata:
```
generated_pins/
  {campaign_id}/
    day_01/
      pin_01_variantA.png
      pin_01_variantB.png
      pin_01_variantC.png
```

---

# Version Notes

**v1.0 (2026-05-27)** — Initial unified library
- 5 prompts (P1, P2, P3, P5, P4) with unified framework
- Dual output (JSON + Markdown) on all prompts
- Strict error handling
- Production-ready for Claude Sonnet 4.6
- Pipeline orchestrator sample included

**Known to do for v1.1**:
- Field-test against 3 real niches (validate quality before MVP launch)
- Tune `max_tokens` per prompt based on actual output sizes
- Add prompt versioning + A/B test framework for the prompts themselves
- Consider extracting JSON schema validation as separate step (Pydantic models)
