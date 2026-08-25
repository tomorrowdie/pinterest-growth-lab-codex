from __future__ import annotations

import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.image_generation_adapter import (
    ImageGenerationAdapter,
    ImageGenerationConfig,
    find_reference_image,
    load_concepts,
    write_manifest,
)


class Phase2ImageGenerationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.job_dir = self.tmp / "jobs" / "job-a"
        (self.job_dir / "outputs").mkdir(parents=True)
        (self.job_dir / "inputs" / "screenshots").mkdir(parents=True)
        self.reference = self.job_dir / "inputs" / "screenshots" / "reference.jpg"
        Image.new("RGB", (736, 1104), "#eef4df").save(self.reference)
        (self.job_dir / "QUICK_MODE_CONTEXT.json").write_text(
            json.dumps(
                {
                    "approved_for_quick_mode": True,
                    "visual_access": {
                        "screenshot_path": "jobs/job-a/inputs/screenshots/reference.jpg",
                    },
                }
            ),
            encoding="utf-8",
        )
        with (self.job_dir / "outputs" / "approved_pin_metadata.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "pin_id",
                    "concept_name",
                    "title",
                    "description",
                    "cta",
                    "primary_keyword",
                    "secondary_keywords",
                    "hashtags",
                ],
            )
            writer.writeheader()
            for index in range(1, 5):
                writer.writerow(
                    {
                        "pin_id": f"KETO-POC-{index:03d}",
                        "concept_name": f"Concept {index}",
                        "title": f"{index + 9} Keto Breakfast Ideas",
                        "description": "Simple breakfast inspiration.",
                        "cta": "Save this idea",
                        "primary_keyword": "keto breakfast ideas",
                        "secondary_keywords": "low carb breakfast",
                        "hashtags": "#KetoBreakfast",
                    }
                )

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def test_local_adapter_generates_four_valid_pinterest_images_and_manifest(self) -> None:
        concepts = load_concepts(self.job_dir / "outputs" / "approved_pin_metadata.csv")
        adapter = ImageGenerationAdapter(
            ImageGenerationConfig(provider="local_pillow", model="test-renderer", width=1000, height=1500)
        )
        images = adapter.generate(concepts, self.reference, self.job_dir / "outputs" / "images")
        csv_path, json_path = write_manifest(self.job_dir, images)

        self.assertEqual(len(images), 4)
        self.assertTrue(csv_path.exists())
        self.assertTrue(json_path.exists())
        for index, generated in enumerate(images, start=1):
            self.assertEqual(generated.image_path.name, f"PIN{index:03d}.png")
            with Image.open(generated.image_path) as image:
                self.assertEqual(image.size, (1000, 1500))

        manifest = json.loads(json_path.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["images"]), 4)
        self.assertEqual(manifest["images"][0]["image_path"], "jobs/job-a/outputs/images/PIN001.png")

    def test_reference_image_resolves_from_quick_mode_context(self) -> None:
        self.assertEqual(find_reference_image(self.job_dir), self.reference)


if __name__ == "__main__":
    unittest.main()
