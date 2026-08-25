from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

from tools.image_generation_adapter import (
    ImageGenerationAdapter,
    ImageGenerationConfig,
    find_reference_image,
    load_concepts,
    write_manifest,
)
from tools.recipe_keto_context import SYSTEM_PROMPT_MARKER


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_job_ready(job_dir: Path) -> None:
    required = [
        job_dir / "MASTER_PROMPT.md",
        job_dir / "SYSTEM_PROMPT.md",
        job_dir / "QUICK_MODE_CONTEXT.json",
        job_dir / "classification.json",
        job_dir / "BLUEPRINT_APPROVED.json",
        job_dir / "claim_check_report.json",
        job_dir / "outputs" / "generated_pin_prompts.md",
        job_dir / "outputs" / "03_pin_blueprint_output.md",
        job_dir / "outputs" / "approved_pin_metadata.csv",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit("Phase 2 cannot run; missing required files: " + ", ".join(missing))

    system_prompt = (job_dir / "SYSTEM_PROMPT.md").read_text(encoding="utf-8").rstrip()
    if not system_prompt.endswith(SYSTEM_PROMPT_MARKER):
        raise SystemExit("Phase 2 cannot run; SYSTEM_PROMPT marker is missing.")

    quick_context = _read_json(job_dir / "QUICK_MODE_CONTEXT.json")
    if not quick_context.get("approved_for_quick_mode"):
        raise SystemExit("Phase 2 cannot run; QUICK_MODE_CONTEXT is not approved for quick mode.")

    blueprint_approval = _read_json(job_dir / "BLUEPRINT_APPROVED.json")
    if blueprint_approval.get("approved") is not True:
        raise SystemExit("Phase 2 cannot run; blueprint is not approved.")

    classification = _read_json(job_dir / "classification.json")
    if classification.get("gating_action") == "stop_and_request_grounding_assets":
        raise SystemExit("Phase 2 cannot run; grounding assets are missing.")

    claim_check = _read_json(job_dir / "claim_check_report.json")
    unresolved = claim_check.get("summary", {}).get("unresolved_risky_claims", 0)
    if unresolved:
        raise SystemExit(f"Phase 2 cannot run; claim check has {unresolved} unresolved risky claims.")


def validate_images(image_paths: list[Path]) -> None:
    for path in image_paths:
        with Image.open(path) as image:
            width, height = image.size
            if width <= 0 or height <= 0:
                raise SystemExit(f"Invalid image dimensions for {path}: {width}x{height}")
            ratio = height / width
            if not 1.45 <= ratio <= 1.55:
                raise SystemExit(f"Invalid Pinterest aspect ratio for {path}: {width}x{height}")
            image.verify()


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Phase 2 Pinterest pin images for an approved job.")
    parser.add_argument("--job", required=True, help="Job id, e.g. 20260825-keto-breakfast-poc")
    parser.add_argument("--root", default=".", help="Project root")
    parser.add_argument("--limit", type=int, default=4, help="Number of images to generate")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    job_dir = root / "jobs" / args.job
    verify_job_ready(job_dir)

    config = ImageGenerationConfig.from_env()
    concepts = load_concepts(job_dir / "outputs" / "approved_pin_metadata.csv", limit=args.limit)
    reference_image = find_reference_image(job_dir)
    output_dir = job_dir / "outputs" / "images"

    adapter = ImageGenerationAdapter(config)
    images = adapter.generate(concepts, reference_image, output_dir)
    validate_images([image.image_path for image in images])
    csv_path, json_path = write_manifest(job_dir, images)

    print(f"provider={config.provider}")
    print(f"model={config.model}")
    print(f"reference_image={reference_image}")
    print(f"manifest_csv={csv_path}")
    print(f"manifest_json={json_path}")
    for image in images:
        print(f"{image.pin_id} -> {image.image_path} ({image.width}x{image.height})")


if __name__ == "__main__":
    main()
