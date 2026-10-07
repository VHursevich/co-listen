import unittest
from neighbors import Catalog


class Items(unittest.TestCase):
    def test_cosine(self):
        model = Catalog(["AB", "AB", "C"])
        self.assertEqual(model.recommend("A", shrink=0), [("B", 1.0)])
        self.assertEqual(model.recommend("AB"), [])

    def test_duplicates(self):
        self.assertEqual(
            Catalog(["AB"]).recommend("A"), Catalog(["AAABB"]).recommend("AA")
        )

    def test_unknown(self):
        self.assertEqual(Catalog(["AB"]).recommend("Z"), [])
