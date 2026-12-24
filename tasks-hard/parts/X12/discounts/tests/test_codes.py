import unittest

from shop.cart import cart_total
from shop.refund import refund


class TestCodes(unittest.TestCase):
    def test_codes(self):
        self.assertEqual(cart_total([("tea", 2.5, 2)], "TEN"), 4.5)
        self.assertEqual(cart_total([("tea", 2.5, 1)], "FIVER", gift=True), 3.5)

    def test_refund(self):
        self.assertEqual(refund([("tea", 2.5, 2)], [("tea", 2.5, 1)], "TEN"), 2.25)


if __name__ == "__main__":
    unittest.main()
