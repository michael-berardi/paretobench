import unittest

from shop.cart import quote


class TestQuote(unittest.TestCase):
    def test_total(self):
        self.assertEqual(quote([("tea", 250, 2), ("cup", 400, 1)])["total"], 900)

    def test_region(self):
        self.assertEqual(quote([("tea", 250, 1)], "ch"), {"goods": 250, "surcharge": 20, "total": 270})


if __name__ == "__main__":
    unittest.main()
