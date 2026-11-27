import unittest
from datetime import datetime, timezone
from pathlib import Path

from oncall_digest.cli import main
from oncall_digest.load import LoadError, in_window, load_incidents
from oncall_digest.stats import mtta, mttr, noisiest

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "incidents.json"


class Tests(unittest.TestCase):
    def test_load_and_window(self):
        inc = load_incidents(EXAMPLE)
        self.assertEqual(len(inc), 5)
        start = datetime(2026, 11, 23, tzinfo=timezone.utc)
        self.assertEqual([i.id for i in in_window(inc, start, datetime(2026, 11, 26, tzinfo=timezone.utc))], ["INC-2043", "INC-2044"])
        with self.assertRaises(LoadError):
            load_incidents(Path("nope.json"))

    def test_stats(self):
        inc = load_incidents(EXAMPLE)
        self.assertEqual(int(mtta(inc).total_seconds() // 60), 5)
        self.assertEqual(int(mttr(inc).total_seconds() // 60), 43)
        self.assertEqual(noisiest(inc, 1), [("checkout-api", 2)])

    def test_cells_are_escaped(self):
        from oncall_digest.render import _cell
        self.assertEqual(_cell("a | b\nc *d*"), "a \\| b c \\*d\\*")

    def test_cli(self):
        self.assertEqual(main([str(EXAMPLE), "--until", "2026-11-27"]), 0)


if __name__ == "__main__":
    unittest.main()
