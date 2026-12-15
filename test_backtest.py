import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from backtest import run
from demo import example


class BacktestTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        example(self.folder)

    def test_event_boundaries(self):
        rows = run(self.folder).set_index("stage")
        self.assertEqual(rows.loc["book_window", "median_sessions"], 3)
        self.assertEqual(rows.loc["effective_issue", "median_sessions"], 17)
        self.assertAlmostEqual(rows.loc["effective_issue", "median_net"],
                               rows.loc["effective_issue", "median_excess"])

    def test_duplicate_rows(self):
        path = self.folder / "events.csv"
        rows = pd.read_csv(path)
        pd.concat([rows, rows]).to_csv(path, index=False)
        self.assertEqual(run(self.folder).cases.sum(), len(rows))
