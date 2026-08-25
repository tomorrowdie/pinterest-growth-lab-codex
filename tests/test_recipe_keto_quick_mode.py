from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import recipe_keto_context


class RecipeKetoQuickModeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def test_quick_mode_one_url_writes_context_without_interview(self) -> None:
        job_dir = self.tmp / "jobs" / "job-a"
        result = recipe_keto_context.write_quick_mode_context(
            job_dir,
            {"pinterest_url": "https://www.pinterest.com/pin/111", "topic": "Keto Breakfast"},
        )

        self.assertTrue(result["can_proceed"])
        self.assertFalse(result["needs_interview"])
        self.assertTrue(result["system_prompt_marker_verified"])
        self.assertTrue((job_dir / "MASTER_PROMPT.md").exists())
        self.assertTrue((job_dir / "SYSTEM_PROMPT.md").exists())
        self.assertTrue((job_dir / "QUICK_MODE_CONTEXT.json").exists())
        system_prompt = (job_dir / "SYSTEM_PROMPT.md").read_text(encoding="utf-8")
        self.assertIn("Generate 3-4 meaningfully distinct pin variations", system_prompt)
        self.assertTrue(system_prompt.rstrip().endswith(recipe_keto_context.SYSTEM_PROMPT_MARKER))

    def test_partial_brief_infers_missing_fields(self) -> None:
        job_dir = self.tmp / "jobs" / "job-partial"
        recipe_keto_context.write_quick_mode_context(
            job_dir,
            {
                "pinterest_url": "https://www.pinterest.com/pin/222",
                "topic": "Keto Breakfast",
                "target_audience": "Busy women 30-45",
            },
        )
        context = json.loads((job_dir / "QUICK_MODE_CONTEXT.json").read_text(encoding="utf-8"))

        self.assertEqual(context["topic"], "Keto Breakfast")
        self.assertEqual(context["audience"], "Busy women 30-45")
        self.assertEqual(context["cta"], "Save this idea")
        self.assertEqual(context["language"], "English")
        self.assertIn("assumptions_used", context)

    def test_guided_mode_keeps_interview_available(self) -> None:
        result = recipe_keto_context.write_quick_mode_context(
            self.tmp / "jobs" / "job-guided",
            {"mode": "guided", "pinterest_url": "https://www.pinterest.com/pin/333"},
        )

        self.assertEqual(result["mode"], "guided")
        self.assertFalse(result["can_proceed"])
        self.assertTrue(result["needs_interview"])
        self.assertFalse((self.tmp / "jobs" / "job-guided" / "MASTER_PROMPT.md").exists())

    def test_visual_access_failure_requests_one_matching_screenshot(self) -> None:
        result = recipe_keto_context.quick_mode_decision(
            {
                "pinterest_url": "https://www.pinterest.com/pin/444",
                "visual_access": "login_wall",
            }
        )

        self.assertFalse(result["can_proceed"])
        self.assertEqual(result["blocker"], "1 matching screenshot for the Pinterest URL")

    def test_stateless_jobs_do_not_inherit_auto_generated_context(self) -> None:
        job_a = self.tmp / "jobs" / "job-a"
        job_b = self.tmp / "jobs" / "job-b"
        recipe_keto_context.write_quick_mode_context(
            job_a,
            {
                "pinterest_url": "https://www.pinterest.com/pin/job-a",
                "topic": "Keto Breakfast",
                "target_audience": "Audience A",
            },
        )
        recipe_keto_context.write_quick_mode_context(
            job_b,
            {
                "pinterest_url": "https://www.pinterest.com/pin/job-b",
                "topic": "Low Carb Dinner",
                "target_audience": "Audience B",
            },
        )

        job_b_text = "\n".join(path.read_text(encoding="utf-8") for path in job_b.iterdir() if path.is_file())
        self.assertIn("Low Carb Dinner", job_b_text)
        self.assertIn("Audience B", job_b_text)
        self.assertIn("https://www.pinterest.com/pin/job-b", job_b_text)
        self.assertNotIn("Keto Breakfast", job_b_text)
        self.assertNotIn("Audience A", job_b_text)
        self.assertNotIn("https://www.pinterest.com/pin/job-a", job_b_text)


if __name__ == "__main__":
    unittest.main()
