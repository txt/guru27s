import json
import subprocess
import sys
import unittest
from tempfile import TemporaryDirectory

from textual.widgets import DataTable, Select, Static

from guru import COURSE_ROOT
from textual_tui import GuruApp


class WorkflowTest(unittest.IsolatedAsyncioTestCase):
    async def test_prevent_mistake_run_and_replay(self):
        with TemporaryDirectory() as moot:
            app = GuruApp(moot)
            async with app.run_test(size=(110, 32)) as pilot:
                task = app.query_one("#task", Select)
                task.value = "regression"
                await pilot.click("#run")
                self.assertIn("numeric goals", str(app.query_one("#status", Static).content))
                self.assertEqual(app.query_one(DataTable).row_count, 0)
                self.assertIsNone(app.last_argv)

                task.value = "classification"
                await pilot.press("ctrl+r")
                app.query_one("#trees", Select).value = 30
                await pilot.press("ctrl+r")
                table = app.query_one(DataTable)
                self.assertEqual(table.row_count, 2)
                self.assertEqual([table.get_row_at(i)[2] for i in range(2)], ["1", "30"])

                argv = app.last_argv
                await pilot.press("f6")
            self.assertIn("--trees 30", app.return_value)
            batch = json.loads(subprocess.check_output(
                [sys.executable, *argv[1:]], text=True, cwd=COURSE_ROOT))
            self.assertEqual(batch["value"], float(table.get_row_at(1)[4]))

    async def test_narrow_terminal(self):
        with TemporaryDirectory() as moot:
            app = GuruApp(moot)
            async with app.run_test(size=(60, 24)) as pilot:
                self.assertTrue(app.screen.has_class("narrow"))
                await pilot.press("ctrl+r")
                self.assertEqual(app.query_one(DataTable).row_count, 1)
