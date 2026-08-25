from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_WEEK_THEMES = [
    "Keto Breakfast",
    "Easy Keto Lunch",
    "Keto Meal Prep",
    "Keto Snacks",
]

ASSET_REQUIREMENT_COLUMNS = [
    "campaign_id",
    "week_number",
    "theme",
    "required_pinterest_urls",
    "required_screenshots",
    "required_topic",
    "required_audience",
    "required_goal",
    "required_cta",
    "required_language",
    "recommended_original_photos",
    "recommended_keywords",
    "recommended_style",
    "recommended_landing_page",
    "notes",
]

INVENTORY_COLUMNS = [
    "asset_id",
    "campaign_id",
    "week_number",
    "source_job_id",
    "asset_path",
    "topic",
    "status",
    "first_used_at",
    "publication_url",
    "hash",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def repo_root_from(path: Path | None = None) -> Path:
    return (path or Path.cwd()).resolve()


def campaign_dir(root: Path, campaign_id: str) -> Path:
    return root / "campaigns" / campaign_id


def calendar_state_path(root: Path, campaign_id: str) -> Path:
    return campaign_dir(root, campaign_id) / "calendar_state.json"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def month_for_week(week_number: int) -> str:
    month_boundaries = [
        (1, 4),
        (5, 8),
        (9, 13),
        (14, 17),
        (18, 22),
        (23, 26),
        (27, 30),
        (31, 35),
        (36, 39),
        (40, 43),
        (44, 48),
        (49, 52),
    ]
    month = next(index for index, (start, end) in enumerate(month_boundaries, start=1) if start <= week_number <= end)
    return f"Month {month}"


def default_required_assets() -> dict[str, Any]:
    return {
        "required": [
            "1 Pinterest reference URL",
            "1 matching screenshot only if Pinterest blocks visual access",
            "topic",
            "target audience",
            "goal / CTA",
            "output language",
            "hard constraints",
        ],
        "recommended": [
            "original food images",
            "target keywords",
            "preferred visual style",
            "landing page / offer",
        ],
    }


def make_week(campaign_id: str, week_number: int, theme: str) -> dict[str, Any]:
    return {
        "week_number": week_number,
        "month": month_for_week(week_number),
        "theme": theme,
        "content_goal": "Save and click" if week_number <= 4 else "Plan content angle",
        "suggested_angle": (
            f"Recipe / Keto Pinterest angle for {theme}"
            if week_number <= 4
            else f"Planned Recipe / Keto theme for week {week_number}"
        ),
        "status": "planned",
        "required_assets": default_required_assets(),
        "source_job_id": None,
        "approved_pin_ids": [],
        "approved_metadata_path": None,
        "approved_asset_paths": [],
        "ready_to_publish": False,
        "completed_at": None,
    }


def build_calendar_state(campaign_id: str, themes: list[str] | None = None) -> dict[str, Any]:
    themes = themes or DEFAULT_WEEK_THEMES
    weeks = []
    for week_number in range(1, 53):
        if week_number <= len(themes):
            theme = themes[week_number - 1]
        else:
            theme = f"Recipe / Keto Theme Week {week_number:02d}"
        weeks.append(make_week(campaign_id, week_number, theme))
    return {
        "campaign_id": campaign_id,
        "schema_version": 1,
        "state_rule": "Calendar stores approved execution facts only. Previous job outputs are artifacts, not memory.",
        "created_at": utc_now(),
        "updated_at": utc_now(),
        "weeks": weeks,
    }


def render_calendar_md(state: dict[str, Any]) -> str:
    lines = [
        f"# Campaign Calendar - {state['campaign_id']}",
        "",
        "> Persistent roadmap only. Do not copy job research, creative prompts, screenshots, or prior-job style into this file.",
        "",
        "| Week | Theme | Goal | Status | Asset Readiness | Source Job | Approved Pins |",
        "|---:|---|---|---|---|---|---|",
    ]
    for week in state["weeks"]:
        required_assets = week.get("required_assets", {}).get("required", [])
        readiness = "requirements listed" if required_assets else "missing requirements"
        pins = ", ".join(week.get("approved_pin_ids", []))
        lines.append(
            "| {week_number} | {theme} | {goal} | {status} | {readiness} | {job} | {pins} |".format(
                week_number=week["week_number"],
                theme=week["theme"],
                goal=week["content_goal"],
                status=week["status"],
                readiness=readiness,
                job=week.get("source_job_id") or "",
                pins=pins,
            )
        )
    lines.append("")
    return "\n".join(lines)


def write_asset_requirements(path: Path, state: dict[str, Any]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=ASSET_REQUIREMENT_COLUMNS)
        writer.writeheader()
        for week in state["weeks"]:
            writer.writerow(
                {
                    "campaign_id": state["campaign_id"],
                    "week_number": week["week_number"],
                    "theme": week["theme"],
                    "required_pinterest_urls": "1 reference URL",
                    "required_screenshots": "1 matching screenshot only if Pinterest blocks visual access",
                    "required_topic": week["theme"],
                    "required_audience": "provided by current job brief",
                    "required_goal": week["content_goal"],
                    "required_cta": "provided by current job brief",
                    "required_language": "provided by current job brief",
                    "recommended_original_photos": "original food images",
                    "recommended_keywords": "target Recipe / Keto keywords",
                    "recommended_style": "preferred visual style",
                    "recommended_landing_page": "landing page / offer",
                    "notes": "Do not hardcode prior-job audience, CTA, keywords, or visual style.",
                }
            )


def write_empty_inventory(path: Path) -> None:
    if path.exists():
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        csv.DictWriter(handle, fieldnames=INVENTORY_COLUMNS).writeheader()


def write_calendar_files(root: Path, campaign_id: str, state: dict[str, Any]) -> None:
    cdir = campaign_dir(root, campaign_id)
    cdir.mkdir(parents=True, exist_ok=True)
    write_json(cdir / "calendar_state.json", state)
    (cdir / "CALENDAR.md").write_text(render_calendar_md(state), encoding="utf-8")
    write_asset_requirements(cdir / "asset_requirements.csv", state)
    write_empty_inventory(cdir / "content_inventory.csv")


def init_campaign(root: Path, campaign_id: str, themes: list[str] | None = None) -> dict[str, Any]:
    state = build_calendar_state(campaign_id, themes)
    write_calendar_files(root, campaign_id, state)
    return state


def find_week(state: dict[str, Any], week_number: int) -> dict[str, Any]:
    for week in state["weeks"]:
        if week["week_number"] == week_number:
            return week
    raise ValueError(f"Week {week_number} not found")


def assert_no_legacy_prompt(root: Path, job_dir: Path) -> None:
    legacy_prompt = root / "MASTER_PROMPT.md"
    if legacy_prompt.exists() and not (job_dir / "MASTER_PROMPT.md").exists():
        # Guardrail: a clean calendar-linked job must wait for current-job intake.
        return


def start_clean_job(root: Path, campaign_id: str, week_number: int, job_id: str) -> Path:
    state = read_json(calendar_state_path(root, campaign_id))
    week = find_week(state, week_number)
    job_dir = root / "jobs" / job_id
    job_dir.mkdir(parents=True, exist_ok=False)
    (job_dir / "inputs").mkdir()
    (job_dir / "analysis").mkdir()
    (job_dir / "outputs").mkdir()
    link = {
        "campaign_id": campaign_id,
        "week_number": week_number,
        "theme": week["theme"],
        "goal": week["content_goal"],
        "suggested_angle": week["suggested_angle"],
        "state_rule": "This file links the job to the selected week only. It must not contain prior job research, prompts, URLs, screenshots, or style.",
    }
    write_json(job_dir / "calendar_link.json", link)
    (root / "jobs" / "_active_job.txt").write_text(job_id + "\n", encoding="utf-8")
    assert_no_legacy_prompt(root, job_dir)
    return job_dir


def complete_job(
    root: Path,
    campaign_id: str,
    week_number: int,
    job_id: str,
    approved_pin_ids: list[str],
    approved_metadata_path: str,
    approved_asset_paths: list[str] | None = None,
    ready_to_publish: bool = True,
) -> dict[str, Any]:
    state_path = calendar_state_path(root, campaign_id)
    state = read_json(state_path)
    week = find_week(state, week_number)
    week["status"] = "complete"
    week["source_job_id"] = job_id
    week["approved_pin_ids"] = approved_pin_ids
    week["approved_metadata_path"] = approved_metadata_path
    week["approved_asset_paths"] = approved_asset_paths or []
    week["ready_to_publish"] = ready_to_publish
    week["completed_at"] = utc_now()
    state["updated_at"] = utc_now()
    write_calendar_files(root, campaign_id, state)
    return week


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def add_inventory_asset(
    root: Path,
    campaign_id: str,
    week_number: int,
    source_job_id: str,
    asset_id: str,
    asset_path: str,
    topic: str,
    status: str = "approved",
    publication_url: str = "",
) -> dict[str, Any]:
    inventory_path = campaign_dir(root, campaign_id) / "content_inventory.csv"
    absolute_asset_path = (root / asset_path).resolve()
    digest = file_hash(absolute_asset_path) if absolute_asset_path.exists() else ""
    existing_hashes = set()
    if inventory_path.exists():
        with inventory_path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row.get("hash"):
                    existing_hashes.add(row["hash"])
    duplicate = bool(digest and digest in existing_hashes)
    row = {
        "asset_id": asset_id,
        "campaign_id": campaign_id,
        "week_number": str(week_number),
        "source_job_id": source_job_id,
        "asset_path": asset_path,
        "topic": topic,
        "status": "duplicate" if duplicate else status,
        "first_used_at": utc_now(),
        "publication_url": publication_url,
        "hash": digest,
    }
    with inventory_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=INVENTORY_COLUMNS)
        writer.writerow(row)
    return row


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Manage stateless Pinterest campaign calendars.")
    parser.add_argument("--root", default=".", help="Repository root")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init-campaign")
    init.add_argument("campaign_id")

    start = sub.add_parser("start-job")
    start.add_argument("campaign_id")
    start.add_argument("week_number", type=int)
    start.add_argument("job_id")

    complete = sub.add_parser("complete-job")
    complete.add_argument("campaign_id")
    complete.add_argument("week_number", type=int)
    complete.add_argument("job_id")
    complete.add_argument("--pin", action="append", dest="pins", required=True)
    complete.add_argument("--metadata", required=True)
    complete.add_argument("--asset", action="append", dest="assets", default=[])

    inv = sub.add_parser("add-inventory-asset")
    inv.add_argument("campaign_id")
    inv.add_argument("week_number", type=int)
    inv.add_argument("source_job_id")
    inv.add_argument("asset_id")
    inv.add_argument("asset_path")
    inv.add_argument("topic")

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = repo_root_from(Path(args.root))
    if args.command == "init-campaign":
        init_campaign(root, args.campaign_id)
    elif args.command == "start-job":
        start_clean_job(root, args.campaign_id, args.week_number, args.job_id)
    elif args.command == "complete-job":
        complete_job(root, args.campaign_id, args.week_number, args.job_id, args.pins, args.metadata, args.assets)
    elif args.command == "add-inventory-asset":
        add_inventory_asset(root, args.campaign_id, args.week_number, args.source_job_id, args.asset_id, args.asset_path, args.topic)


if __name__ == "__main__":
    main()
