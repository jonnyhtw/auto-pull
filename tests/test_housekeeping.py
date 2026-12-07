import os
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class HousekeepingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = subprocess.check_output(
            ["cylc", "config", str(ROOT), "-i", "[runtime][housekeeping]post-script"],
            text=True,
        )

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.run_dir = Path(self.temp.name)
        self.job_dir = self.run_dir / "log" / "job"
        self.job_dir.mkdir(parents=True)
        self.cycles = [f"20261207T{hour:02d}00Z" for hour in range(6)]
        for cycle in self.cycles:
            (self.job_dir / cycle).mkdir()
        with sqlite3.connect(self.run_dir / "log" / "db") as db:
            db.execute("CREATE TABLE task_pool (cycle TEXT)")

    def run_housekeeping(self, current_cycle):
        return subprocess.run(
            ["bash", "-e", "-c", self.script],
            env={
                **os.environ,
                "CYLC_WORKFLOW_RUN_DIR": str(self.run_dir),
                "CYLC_TASK_CYCLE_POINT": current_cycle,
            },
            capture_output=True,
            text=True,
        )

    def test_keeps_recent_and_active_cycles(self):
        with sqlite3.connect(self.run_dir / "log" / "db") as db:
            db.execute("INSERT INTO task_pool VALUES (?)", (self.cycles[0],))

        result = self.run_housekeeping(self.cycles[-1])

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Tidied job logs for cycle " + self.cycles[1], result.stdout)
        self.assertIn("Tidied job logs for cycle " + self.cycles[2], result.stdout)
        self.assertIn("Housekeeping removed logs for 2 cycles.", result.stdout)
        self.assertEqual(
            {path.name for path in self.job_dir.iterdir()},
            {self.cycles[0], *self.cycles[-3:]},
        )

    def test_keeps_current_cycle_when_older_than_latest_three(self):
        result = self.run_housekeeping(self.cycles[1])

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            {path.name for path in self.job_dir.iterdir()},
            set(self.cycles[1:]),
        )

    def test_reports_one_tidied_cycle_in_singular(self):
        with sqlite3.connect(self.run_dir / "log" / "db") as db:
            db.executemany("INSERT INTO task_pool VALUES (?)", [(cycle,) for cycle in self.cycles[:2]])

        result = self.run_housekeeping(self.cycles[-1])

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Tidied job logs for cycle " + self.cycles[2], result.stdout)
        self.assertIn("Housekeeping removed logs for 1 cycle.", result.stdout)

    def test_unexpected_entry_stops_cleanup(self):
        (self.job_dir / "unexpected").mkdir()

        result = self.run_housekeeping(self.cycles[-1])

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(list(self.job_dir.iterdir())), 7)

    def test_missing_database_stops_cleanup(self):
        (self.run_dir / "log" / "db").unlink()

        result = self.run_housekeeping(self.cycles[-1])

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(list(self.job_dir.iterdir())), 6)

    def test_reports_when_no_logs_need_removing(self):
        result = self.run_housekeeping(self.cycles[0])

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No job logs needed removing.", result.stdout)
        self.assertEqual(len(list(self.job_dir.iterdir())), 6)


if __name__ == "__main__":
    unittest.main()
