import subprocess, sys, unittest
from shop.cart import quote
from shop.codes import apply_code
from shop.refund import refund


def cli(*a):
    r = subprocess.run([sys.executable, "-m", "shop", *a], capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


class Hidden(unittest.TestCase):
    def test_quote(self):
        items = [("tea", 335, 3), ("cup", 10, 1)]
        self.assertEqual(quote(items), {"goods": 1015, "surcharge": 0, "gift": 0, "total": 1015})
        self.assertEqual(quote(items, code="TEN")["goods"], 1015 - 102)
        self.assertEqual(quote(items, "ch", "TEN", True), {"goods": 913, "surcharge": 73, "gift": 350, "total": 1336})
        self.assertEqual(quote([("a", 499, 1)], "ch", "FIVER", True), {"goods": 0, "surcharge": 0, "gift": 350, "total": 350})
        self.assertEqual(quote([]), {"goods": 0, "surcharge": 0, "gift": 0, "total": 0})
        for v in quote(items, "ch", "TEN", True).values(): self.assertIs(type(v), int)

    def test_bad(self):
        for kw in ({"region": "us"}, {"code": "NOPE"}):
            with self.assertRaises(ValueError): quote([("a", 100, 1)], **kw)
        with self.assertRaises(ValueError): quote([("a", 100, 0)])

    def test_codes(self):
        self.assertEqual([apply_code(c, 5) for c in (None, "TEN", "FIVER")], [5, 4, 0])
        self.assertEqual(apply_code("TEN", 4), 4); self.assertIs(type(apply_code("TEN", 999)), int)

    def test_refund(self):
        b, k = [("a", 335, 3)], [("a", 335, 1)]
        self.assertEqual(refund(b, k), 670); self.assertEqual(refund(b, k, "TEN"), (1005 - 101) - (335 - 34))
        self.assertEqual(refund(b, k, "TEN", "ch"), quote(b, "ch", "TEN")["total"] - quote(k, "ch", "TEN")["total"])
        self.assertEqual(refund(k, b), 0); self.assertIs(type(refund(b, k, "TEN")), int)

    def test_cli(self):
        self.assertEqual(cli("total", "a:b:3.35:3"), (0, "10.05", ""))
        self.assertEqual(cli("total", "--gift", "--region", "ch", "--code", "TEN", "tea:3.35:3", "cup:0.10:1"), (0, "13.36", ""))
        self.assertEqual(cli("total", "--code", "TEN", "--region", "ch", "tea:3.35:3", "cup:0.10:1")[1], "9.86")
        self.assertEqual(cli("refund", "--region", "ch", "--code", "FIVER", "a:10:2", "--", "a:10:1")[:2], (0, "10.80"))
        self.assertEqual(cli("refund", "a:10:2", "--")[:2], (0, "20.00"))
        self.assertEqual(cli("refund", "--gift", "a:10:2", "--", "a:10:1")[:2], (0, "10.00"))
        for a in (["total", "--region", "us", "a:1:1"], ["total", "--code", "X", "a:1:1"], ["total", "a:1:0"], ["total", "a:1.005:1"], ["refund", "--code", "X", "a:1:1", "--"]):
            rc, out, err = cli(*a); self.assertEqual((rc, out), (1, "")); self.assertTrue(err.startswith("shop: "), err); self.assertNotIn("Traceback", err)


unittest.main()
