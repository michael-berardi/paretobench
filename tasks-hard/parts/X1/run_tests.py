import unittest

from pool import Pool


class TestPool(unittest.TestCase):
    def test_results(self):
        p = Pool(2, 4)
        self.assertEqual([j.result() for j in [p.submit(pow, 2, n) for n in range(10)]], [2 ** n for n in range(10)])
        p.close()

    def test_error(self):
        p = Pool(1, 4)
        with self.assertRaises(ZeroDivisionError):
            p.submit(lambda: 1 // 0).result()
        p.close()

    def test_callback_sees_stats(self):
        p, seen = Pool(2, 4), []
        p.on_done(lambda job: seen.append(p.stats()["done"]))
        for j in [p.submit(int) for _ in range(5)]:
            j.result()
        p.close()
        self.assertEqual(len(seen), 5)


if __name__ == "__main__":
    unittest.main()
