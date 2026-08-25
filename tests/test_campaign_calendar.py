from __future__ import annotations

import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import campaign_calendar


class CampaignCalendarTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "jobs").mkdir()
        (self.tmp / "MASTER_PROMPT.md").write_text("legacy prompt must not be loaded\n", encoding="utf-8")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def test_campaign_creation_writes_52_week_state_and_views(self) -> None:
        state = campaign_calendar.init_campaign(self.tmp, "keto-test")
        self.assertEqual(len(state["weeks"]), 52)
        self.assertTrue((self.tmp / "campaigns" / "keto-test" / "calendar_state.json").exists())
        self.assertTrue((self.tmp / "campaigns" / "keto-test" / "CALENDAR.md").exists())
        self.assertTrue((self.tmp / "campaigns" / "keto-test" / "asset_requirements.csv").exists())
        self.assertTrue((self.tmp / "campaigns" / "keto-test" / "content_inventory.csv").exists())
        self.assertEqual(state["weeks"][0]["theme"], "Keto Breakfast")
        self.assertEqual(state["weeks"][4]["month"], "Month 2")
        self.assertIn("1 Pinterest reference URL", state["weeks"][0]["required_assets"]["required"])
        self.assertNotIn("3-5 Pinterest competitor URLs", state["weeks"][0]["required_assets"]["required"])
        with (self.tmp / "campaigns" / "keto-test" / "asset_requirements.csv").open(newline="", encoding="utf-8") as handle:
            first_row = next(csv.DictReader(handle))
        self.assertEqual(first_row["required_pinterest_urls"], "1 reference URL")
        self.assertEqual(first_row["required_screenshots"], "1 matching screenshot only if Pinterest blocks visual access")

    def test_clean_job_creation_links_only_selected_week(self) -> None:
        campaign_calendar.init_campaign(self.tmp, "keto-test")
        job_dir = campaign_calendar.start_clean_job(self.tmp, "keto-test", 1, "job-a")
        link = json.loads((job_dir / "calendar_link.json").read_text(encoding="utf-8"))
        self.assertEqual(link["campaign_id"], "keto-test")
        self.assertEqual(link["week_number"], 1)
        self.assertEqual(link["theme"], "Keto Breakfast")
        self.assertFalse((job_dir / "MASTER_PROMPT.md").exists())
        self.assertFalse((job_dir / "SYSTEM_PROMPT.md").exists())
        self.assertEqual((self.tmp / "jobs" / "_active_job.txt").read_text(encoding="utf-8").strip(), "job-a")

    def test_completion_writes_minimal_summary_only(self) -> None:
        campaign_calendar.init_campaign(self.tmp, "keto-test")
        campaign_calendar.start_clean_job(self.tmp, "keto-test", 1, "job-a")
        week = campaign_calendar.complete_job(
            self.tmp,
            "keto-test",
            1,
            "job-a",
            ["P001", "P002"],
            "jobs/job-a/outputs/approved_pin_metadata.csv",
            ["assets/approved/keto-test/week-01/P001.png"],
        )
        self.assertEqual(week["status"], "complete")
        self.assertEqual(week["source_job_id"], "job-a")
        self.assertNotIn("competitor_analysis", week)
        self.assertNotIn("MASTER_PROMPT", json.dumps(week))
        self.assertNotIn("generated_pin_prompts", json.dumps(week))

    def test_job_b_does_not_inherit_job_a_creative_context(self) -> None:
        campaign_calendar.init_campaign(self.tmp, "keto-test")
        job_a = campaign_calendar.start_clean_job(self.tmp, "keto-test", 1, "job-a")
        (job_a / "outputs" / "03_pin_blueprint_output.md").write_text("Job A visual style: mint flat lay\n", encoding="utf-8")
        campaign_calendar.complete_job(
            self.tmp,
            "keto-test",
            1,
            "job-a",
            ["P001"],
            "jobs/job-a/outputs/approved_pin_metadata.csv",
        )
        job_b = campaign_calendar.start_clean_job(self.tmp, "keto-test", 2, "job-b")
        job_b_text = "\n".join(p.read_text(encoding="utf-8") for p in job_b.rglob("*") if p.is_file())
        self.assertIn("Easy Keto Lunch", job_b_text)
        self.assertNotIn("mint flat lay", job_b_text)
        self.assertNotIn("job-a", job_b_text.lower())
        self.assertFalse((job_b / "outputs" / "03_pin_blueprint_output.md").exists())

    def test_inventory_hash_detects_exact_duplicate_without_creative_reuse(self) -> None:
        campaign_calendar.init_campaign(self.tmp, "keto-test")
        asset = self.tmp / "asset.txt"
        asset.write_text("same approved image bytes\n", encoding="utf-8")
        row1 = campaign_calendar.add_inventory_asset(
            self.tmp, "keto-test", 1, "job-a", "P001", "asset.txt", "Keto Breakfast"
        )
        row2 = campaign_calendar.add_inventory_asset(
            self.tmp, "keto-test", 2, "job-b", "P002", "asset.txt", "Easy Keto Lunch"
        )
        self.assertEqual(row1["status"], "approved")
        self.assertEqual(row2["status"], "duplicate")
        with (self.tmp / "campaigns" / "keto-test" / "content_inventory.csv").open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 2)
        self.assertNotIn("visual_style", rows[0])


if __name__ == "__main__":
    unittest.main()
