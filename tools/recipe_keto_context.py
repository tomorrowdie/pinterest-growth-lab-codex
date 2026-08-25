from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SYSTEM_PROMPT_MARKER = "[PINTEREST_SYSTEM_PROMPT_INSTALLED_V1]"

GUIDED_MODE_TOKENS = {
    "guided",
    "guided mode",
    "interview",
    "interview mode",
    "ask me",
}

BLOCKED_VISUAL_STATUSES = {"blocked", "insufficient", "login_wall", "partial"}


def _clean(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _first_nonempty(brief: dict[str, Any], *keys: str, default: str) -> str:
    for key in keys:
        value = _clean(brief.get(key))
        if value:
            return value
    return default


def guided_mode_requested(brief: dict[str, Any]) -> bool:
    mode = _clean(brief.get("mode") or brief.get("mode_request")).lower()
    return mode in GUIDED_MODE_TOKENS


def quick_mode_decision(brief: dict[str, Any]) -> dict[str, Any]:
    if guided_mode_requested(brief):
        return {
            "mode": "guided",
            "can_proceed": False,
            "needs_interview": True,
            "blocker": None,
        }

    pinterest_url = _first_nonempty(
        brief,
        "pinterest_url",
        "reference_url",
        "url",
        default="",
    )
    if not pinterest_url:
        return {
            "mode": "quick",
            "can_proceed": False,
            "needs_interview": False,
            "blocker": "1 Pinterest reference URL",
        }

    visual_status = _clean(brief.get("visual_access") or brief.get("url_analysis_status")).lower()
    screenshot = _first_nonempty(
        brief,
        "screenshot_path",
        "screenshot",
        "reference_screenshot",
        default="",
    )
    if visual_status in BLOCKED_VISUAL_STATUSES and not screenshot:
        return {
            "mode": "quick",
            "can_proceed": False,
            "needs_interview": False,
            "blocker": "1 matching screenshot for the Pinterest URL",
        }

    return {
        "mode": "quick",
        "can_proceed": True,
        "needs_interview": False,
        "blocker": None,
    }


def build_quick_context(brief: dict[str, Any]) -> dict[str, Any]:
    topic = _first_nonempty(
        brief,
        "topic",
        "calendar_theme",
        "theme",
        default="Recipe / Keto inspiration",
    )
    audience = _first_nonempty(
        brief,
        "target_audience",
        "audience",
        default="Pinterest users looking for practical low-carb meal ideas",
    )
    goal = _first_nonempty(
        brief,
        "goal_desired_action",
        "goal",
        "desired_action",
        default="Save the pin and click through for the full recipe or meal idea",
    )
    cta = _first_nonempty(
        brief,
        "cta_preference",
        "cta",
        default="Save this idea",
    )
    language = _first_nonempty(
        brief,
        "output_language",
        "language",
        default="English",
    )
    pinterest_url = _first_nonempty(
        brief,
        "pinterest_url",
        "reference_url",
        "url",
        default="",
    )

    assumptions = [
        "Recipe/Keto Phase 1 Quick Mode is used because no guided interview was requested.",
        "The job is treated as Type A informational content unless classification later detects a specific product or service.",
        "No medical, guaranteed weight-loss, disease-treatment, or quantified outcome claims may be invented.",
        "The single Pinterest URL is the only current reference source; generate 3-4 distinct pin variations from that direction.",
    ]

    return {
        "mode": "quick",
        "approved_for_quick_mode": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "topic": topic,
        "audience": audience,
        "goal": goal,
        "cta": cta,
        "language": language,
        "pinterest_url": pinterest_url,
        "pin_format": "Vertical Pinterest pin, 2:3 ratio, clear mobile-first text hierarchy",
        "copy_formula": "Benefit-led recipe hook with curiosity or easy-meal framing",
        "review_cadence": "Blueprint approval before batch generation; claim check before final approval",
        "brand_voice": "Clear, practical, appetizing, and save-worthy",
        "positioning": "Simple low-carb meal ideas that feel achievable for busy home cooks",
        "proof_points": "None supplied; do not invent credentials, nutrition numbers, or results.",
        "hard_constraints": [
            "Do not claim medical benefits, guaranteed weight loss, detox effects, or disease treatment.",
            "Do not invent nutrition values, exact macros, prep times, or ingredients absent from supplied context.",
            "Do not reuse prior job outputs, URLs, screenshots, metadata, visual styles, or generated assets.",
            "Do not generate Phase 2 image files in Phase 1.",
        ],
        "assumptions_used": assumptions,
    }


def render_master_prompt(context: dict[str, Any]) -> str:
    constraints = "\n".join(f"- {item}" for item in context["hard_constraints"])
    assumptions = "\n".join(f"- {item}" for item in context["assumptions_used"])
    return (
        "# MASTER_PROMPT\n\n"
        "ROLE: Pinterest Recipe/Keto content strategist\n"
        f"BUSINESS & OFFER: Informational Recipe/Keto content around {context['topic']}\n"
        f"AUDIENCE: {context['audience']}\n"
        f"DESIRED ACTION (lead goal): {context['goal']}\n"
        f"POSITIONING / DIFFERENTIATION: {context['positioning']}\n"
        f"VERIFIED PROOF POINTS: {context['proof_points']}\n"
        f"BRAND VOICE: {context['brand_voice']}\n"
        "HARD CONSTRAINTS (never do):\n"
        f"{constraints}\n"
        "SUCCESS METRIC: Saves, outbound clicks, and approval-ready pin concepts\n\n"
        "ASSUMPTIONS USED:\n"
        f"{assumptions}\n"
    )


def render_system_prompt(context: dict[str, Any]) -> str:
    assumptions = "\n".join(f"- {item}" for item in context["assumptions_used"])
    return (
        "# SYSTEM_PROMPT\n\n"
        "You are a Pinterest Recipe/Keto Phase 1 generation agent.\n\n"
        f"Pin format: {context['pin_format']}\n"
        f"Copy formula: {context['copy_formula']}\n"
        f"CTA rules: Prefer '{context['cta']}' or a close save/click CTA. Do not use medical or guaranteed-result CTAs.\n"
        f"Language: {context['language']}\n"
        f"Review cadence: {context['review_cadence']}\n"
        f"Reference source: {context['pinterest_url']}\n\n"
        "Generation rules:\n"
        "- Generate 3-4 meaningfully distinct pin variations from the single reference direction.\n"
        "- Vary headline, layout/composition, hierarchy, CTA emphasis, and image concept.\n"
        "- Keep all outputs inside the current job folder.\n"
        "- Run classification, blueprint approval, and claim check as required by the pipeline.\n"
        "- Type B facts must come only from facts.json; missing Type B grounding blocks generation.\n"
        "- Phase 1 produces text, metadata, concepts, and image prompts only; no PNG files.\n\n"
        "ASSUMPTIONS USED:\n"
        f"{assumptions}\n\n"
        f"{SYSTEM_PROMPT_MARKER}\n"
    )


def write_quick_mode_context(job_dir: Path, brief: dict[str, Any]) -> dict[str, Any]:
    decision = quick_mode_decision(brief)
    if not decision["can_proceed"]:
        return decision

    context = build_quick_context(brief)
    job_dir.mkdir(parents=True, exist_ok=True)
    (job_dir / "MASTER_PROMPT.md").write_text(render_master_prompt(context), encoding="utf-8")
    (job_dir / "SYSTEM_PROMPT.md").write_text(render_system_prompt(context), encoding="utf-8")
    (job_dir / "QUICK_MODE_CONTEXT.json").write_text(
        json.dumps(context, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    verified = (job_dir / "SYSTEM_PROMPT.md").read_text(encoding="utf-8").rstrip().endswith(
        SYSTEM_PROMPT_MARKER
    )
    return {
        **decision,
        "master_prompt_path": str(job_dir / "MASTER_PROMPT.md"),
        "system_prompt_path": str(job_dir / "SYSTEM_PROMPT.md"),
        "quick_mode_context_path": str(job_dir / "QUICK_MODE_CONTEXT.json"),
        "system_prompt_marker_verified": verified,
    }
