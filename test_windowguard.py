import unittest
import random
from concurrent.futures import ThreadPoolExecutor
from windowguard import Window


class Tests(unittest.TestCase):
    def setUp(self):
        self.t = 0
        self.w = Window(2, 60, clock=lambda: self.t)

    def test_recovers_without_intervening_request(self):
        self.assertEqual([self.w.reserve() for _ in range(3)], [0, 0, 60])
        self.t = 61
        self.assertEqual(self.w.reserve(), 0)

    def test_boundary_and_stagger(self):
        self.w.reserve()
        self.t = 3
        self.w.reserve()
        self.t = 59.5
        self.assertEqual(self.w.reserve(), 0.5)
        self.t = 60
        self.assertEqual(self.w.reserve(), 0)
        self.assertEqual(self.w.reserve(), 3)

    def test_cooldown_does_not_consume_quota(self):
        self.w.defer(80)
        self.w.defer(10)
        self.assertEqual(self.w.reserve(), 80)
        self.t = 80
        self.assertEqual([self.w.reserve() for _ in range(2)], [0, 0])

    def test_longest_gate_wins(self):
        self.w.reserve()
        self.w.reserve()
        self.w.defer(5)
        self.assertEqual(self.w.reserve(), 60)

    def test_concurrent(self):
        with ThreadPoolExecutor(16) as pool:
            delays = list(pool.map(lambda _: self.w.reserve(), range(200)))
        self.assertEqual(delays.count(0), 2)

    def test_cooldown_extension_across_window_expiry(self):
        self.w.reserve()
        self.w.reserve()
        self.t = 45
        self.w.defer(30)
        self.t = 55
        self.w.defer(2)
        self.t = 60
        self.assertEqual(self.w.reserve(), 15)
        self.t = 75
        self.assertEqual(self.w.reserve(), 0)

    def test_invalid(self):
        for bad in (True, 0, -1, float("nan"), float("inf"), "3"):
            with self.assertRaises(ValueError):
                Window(bad, 60)
            with self.assertRaises(ValueError):
                self.w.defer(bad)

    def test_against_history(self):
        rng = random.Random(17)
        accepted = []
        for _ in range(2000):
            self.t += rng.randrange(20)
            active = [x for x in accepted if x > self.t - 60]
            expected = 0 if len(active) < 2 else active[0] + 60 - self.t
            self.assertEqual(self.w.reserve(), expected)
            if not expected:
                accepted.append(self.t)


if __name__ == "__main__":
    unittest.main()
