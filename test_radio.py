from datetime import date
import unittest, tempfile
from pathlib import Path
from radio.events import catalog, snapshots
from radio.evaluate import evaluate
from radio.retrieve import Radio


class TestRadio(unittest.TestCase):
    def setUp(self):
        self.items = catalog("fixtures/catalog.csv")
        self.day = date(2025, 2, 1)
        self.h, self.test, self.late = snapshots(
            "fixtures/plays.csv", self.items, self.day
        )
        self.r = Radio(self.items, self.h, self.day)

    def test_data_boundary(self):
        self.assertEqual(self.late, 30)
        self.assertNotIn("N", self.r.items)
        self.assertTrue(all(not t & self.h.get(u, set()) for u, t in self.test.items()))
        self.assertFalse(any("M" in values for values in self.h.values()))

    def test_one_listener(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "plays"
            f.write_text(
                "day,listener,recording,seconds\n2025-01-30,x,A,30\n2025-01-31,x,B,29\n2025-02-01,x,A,35\n2025-02-01,x,C,34\n2025-02-15,x,B,50\n"
            )
            self.assertEqual(
                snapshots(f, self.items, self.day), ({"x": {"A"}}, {"x": {"C"}}, 0)
            )

    def test_seed(self):
        self.assertEqual(self.r.recommend("AAB"), self.r.recommend("BA"))
        self.assertFalse(set("AB") & {r["id"] for r in self.r.recommend("AB")})

    def test_launch_day(self):
        self.assertTrue(self.r.recommend("M", mode="tags"))
        self.assertFalse(self.r.recommend("M", mode="listeners"))
        self.assertTrue(self.r.recommend("M")[0]["tag_score"] > 0)

    def test_unavailable_seed(self):
        with self.assertRaises(ValueError):
            self.r.recommend("N")

    def test_cap(self):
        result = self.r.recommend("D", k=8, per_collection=1)
        self.assertGreater(len(result), 1)
        self.assertEqual(
            len(result), len({self.items[x["id"]].collection for x in result})
        )

    def test_missing_history(self):
        rows = self.r.recommend([], diversity=0)
        self.assertTrue(all(x["fallback"] for x in rows))
        self.assertEqual(
            [x["id"] for x in rows],
            [x["id"] for x in self.r.recommend([], mode="popular")],
        )

    def test_cold_and_warm(self):
        for row in evaluate(self.r, self.test, 3):
            self.assertEqual(row["overall"]["listeners"], 118)
            self.assertEqual(row["cold"]["listeners"], 14)
            if row["model"] == "listeners":
                self.assertEqual(row["cold"]["fill"], 0)

    def test_empty_targets(self):
        with self.assertRaises(ValueError):
            list(evaluate(self.r, {}))

    def test_repeated_inputs(self):
        self.assertEqual(
            self.r.recommend("E"),
            Radio(self.items, dict(reversed(list(self.h.items()))), self.day).recommend(
                "E"
            ),
        )


class Coverage(unittest.TestCase):
    def test_only_future_titles(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "plays"
            f.write_text(
                "day,listener,recording,seconds\n2025-02-01,first,A,35\n2025-02-14,late,N,35\n"
            )
            items = catalog("fixtures/catalog.csv")
            _, targets, n = snapshots(f, items, date(2025, 2, 1))
            self.assertEqual((targets, n), ({"first": {"A"}, "late": set()}, 1))
