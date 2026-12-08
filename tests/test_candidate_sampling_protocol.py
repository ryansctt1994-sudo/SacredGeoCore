"""Candidate protocol reference vectors, not R2 or a new kernel receipt."""
import hashlib
import random
import unittest

from candidate_protocols.rng_v1 import CounterRNG, DOMAIN, PROTOCOL


class TestCandidateCounterRNG(unittest.TestCase):
    def test_frozen_stream_bytes(self):
        self.assertEqual(PROTOCOL, "sgc-sha256-counter-fy/1")
        self.assertEqual(CounterRNG(0).read(48).hex(),
            "303e62ac9a0755c0fb21da124682938bfafbc090e684e7406a4f7706a2b0c2b"
            "306bc6906327da91b604556d9ca7e023d")
        self.assertEqual(CounterRNG(0).read(32),
                         hashlib.sha256(DOMAIN + bytes(16) + bytes(8)).digest())

    def test_frozen_rejection_and_sampling_vectors(self):
        r = CounterRNG(20261130)
        self.assertEqual([r.randbelow(x) for x in (3, 10, 200, 5000, 1 << 32, 256)],
                         [0, 9, 76, 617, 4224551805, 61])
        self.assertEqual(CounterRNG(20261130).shuffle(list(range(1, 16))),
                         [3, 8, 1, 14, 12, 2, 15, 9, 4, 7, 11, 5, 13, 6, 10])
        self.assertEqual(CounterRNG(20261130).sample_range(1, 150, 10, sort=True),
                         [10, 43, 67, 74, 78, 97, 112, 129, 142, 146])

    def test_sample_full_unique_and_nonmutating_shuffle(self):
        xs = list(range(100))
        self.assertEqual(sorted(CounterRNG(5).shuffle(xs)), xs)
        self.assertEqual(xs, list(range(100)))
        self.assertEqual(sorted(CounterRNG(123).sample_range(0, 9, 10)), list(range(10)))
        self.assertEqual(CounterRNG(1).sample_range(4, 4, 0), [])

    def test_invalid_parameters_fail_closed(self):
        for seed in (-1, 1 << 128, True, 0.1, "2"):
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                CounterRNG(seed)
        for bound in (0, -1, False, 3.5, 1 << 65):
            with self.subTest(bound=bound), self.assertRaises(ValueError):
                CounterRNG(0).randbelow(bound)
        for args in ((10, 9, 1), (1, 3, 4), (1, 3, -1), (1, 3, True),
                     (1, (1 << 64) + 1, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                CounterRNG(0).sample_range(*args)

    def test_legacy_sample_is_explicitly_distinct(self):
        # A v0.1-era CPython random.sample observation, NOT a future guarantee.
        r = random.Random(20261130)
        self.assertEqual(r.sample(range(1, 151), 10),
                         [36, 150, 15, 86, 90, 77, 24, 44, 80, 1])
        self.assertNotEqual(CounterRNG(20261130).sample_range(1, 150, 10),
                            [36, 150, 15, 86, 90, 77, 24, 44, 80, 1])


if __name__ == "__main__":
    unittest.main()
