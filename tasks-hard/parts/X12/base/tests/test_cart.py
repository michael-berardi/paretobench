import unittest

from shop.cart import cart_total


class TestCart(unittest.TestCase):
    def test_total(self):
        self.assertEqual(cart_total([("tea", 2.5, 2), ("cup", 4.0, 1)]), 9.0)


if __name__ == "__main__":
    unittest.main()
