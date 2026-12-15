"""Tests for file_organizer. Run: python3 -m unittest test_file_organizer -v"""

import os
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from file_organizer import apply_plan, category_for, plan_moves


class CategoryTest(unittest.TestCase):
    def test_known_and_unknown_extensions(self):
        self.assertEqual(category_for(Path("photo.JPG")), "Images")  # case-insensitive
        self.assertEqual(category_for(Path("notes.md")), "Documents")
        self.assertEqual(category_for(Path("data.parquet")), "Other")
        self.assertEqual(category_for(Path("LICENSE")), "NoExtension")


class PlanAndApplyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name: str, text: str = "x") -> Path:
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_dry_run_plan_changes_nothing(self):
        self.make("a.png")
        self.make("b.txt")
        plan = plan_moves(self.folder)
        self.assertEqual(len(plan), 2)
        # Planning alone must not move or create anything.
        self.assertTrue((self.folder / "a.png").exists())
        self.assertFalse((self.folder / "Images").exists())

    def test_apply_moves_into_category_folders(self):
        self.make("a.png")
        self.make("b.txt")
        result = apply_plan(plan_moves(self.folder))
        self.assertEqual(len(result["moved"]), 2)
        self.assertTrue((self.folder / "Images" / "a.png").exists())
        self.assertTrue((self.folder / "Documents" / "b.txt").exists())
        # Re-running afterwards finds nothing left at the top level.
        self.assertEqual(plan_moves(self.folder), [])

    def test_never_overwrites_existing_file(self):
        (self.folder / "Images").mkdir()
        (self.folder / "Images" / "a.png").write_text("old", encoding="utf-8")
        self.make("a.png", "new")
        apply_plan(plan_moves(self.folder))
        self.assertEqual((self.folder / "Images" / "a.png").read_text(), "old")
        self.assertEqual((self.folder / "Images" / "a (1).png").read_text(), "new")

    def test_hidden_files_and_subfolders_are_skipped(self):
        self.make(".hidden.txt")
        (self.folder / "already").mkdir()
        (self.folder / "already" / "inner.txt").write_text("x", encoding="utf-8")
        self.assertEqual(plan_moves(self.folder), [])

    def test_group_by_month_uses_modified_time(self):
        path = self.make("report.txt")
        stamp = datetime(2026, 3, 15, 12, 0).timestamp()
        os.utime(path, (stamp, stamp))
        plan = plan_moves(self.folder, by="month")
        self.assertEqual(plan[0]["group"], "2026-03")
        self.assertEqual(plan[0]["destination"], self.folder / "2026-03" / "report.txt")

    def test_bad_arguments_raise(self):
        with self.assertRaises(ValueError):
            plan_moves(self.folder, by="size")
        with self.assertRaises(NotADirectoryError):
            plan_moves(self.folder / "does-not-exist")


if __name__ == "__main__":
    unittest.main()
