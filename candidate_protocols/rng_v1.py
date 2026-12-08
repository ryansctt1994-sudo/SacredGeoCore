"""Candidate portable SHA-256 counter stream and rejection-sampled selection.

NOT used by Sacred Mathematics Core v0.1 receipts or LOOM preregistrations.
It is not a cryptographic key generator or a statistical null-model justification.
"""
from __future__ import annotations

import hashlib

PROTOCOL = "sgc-sha256-counter-fy/1"
DOMAIN = b"SGC-RNG-v1\x00"
MAX_SEED = 1 << 128
MAX_COUNTER = 1 << 64


class CounterRNG:
    """Fixed bytes: SHA256(DOMAIN || seed:16BE || counter:8BE), counters from 0."""

    def __init__(self, seed: int):
        if type(seed) is not int or not 0 <= seed < MAX_SEED:
            raise ValueError("seed must be a 128-bit unsigned integer (not bool)")
        self._seed = seed.to_bytes(16, "big")
        self._counter = 0
        self._buffer = b""

    def read(self, count: int) -> bytes:
        if type(count) is not int or count < 0:
            raise ValueError("read count must be a nonnegative integer")
        while len(self._buffer) < count:
            if self._counter >= MAX_COUNTER:
                raise OverflowError("counter stream exhausted")
            self._buffer += hashlib.sha256(
                DOMAIN + self._seed + self._counter.to_bytes(8, "big")
            ).digest()
            self._counter += 1
        out, self._buffer = self._buffer[:count], self._buffer[count:]
        return out

    def randbelow(self, bound: int) -> int:
        """Uniform in [0,bound) using unsigned big-endian bytes with rejection."""
        if type(bound) is not int or not 1 <= bound <= MAX_COUNTER:
            raise ValueError("bound must be an integer in [1, 2**64]")
        width = max(1, (bound.bit_length() + 7) // 8)
        space = 1 << (8 * width)
        threshold = space - (space % bound)
        while True:
            x = int.from_bytes(self.read(width), "big")
            if x < threshold:
                return x % bound

    def shuffle(self, items):
        """Return a shuffled list; descending Fisher-Yates, without mutation."""
        values = list(items)
        for i in range(len(values) - 1, 0, -1):
            j = self.randbelow(i + 1)
            values[i], values[j] = values[j], values[i]
        return values

    def sample_range(self, low: int, high: int, count: int, *, sort: bool = False):
        """Sample integers from inclusive [low,high] without replacement.

        Sparse forward Fisher-Yates: O(count) memory, O(count) random draws
        except where rejection draws consume additional bytes.
        """
        if any(type(v) is not int for v in (low, high, count)):
            raise ValueError("range and sample count must be integers (not bool)")
        size = high - low + 1
        if not 1 <= size <= MAX_COUNTER or not 0 <= count <= size or type(sort) is not bool:
            raise ValueError("invalid sample range, count or sort flag")
        assigned = {}
        chosen = []
        for i in range(count):
            j = i + self.randbelow(size - i)
            chosen.append(low + assigned.get(j, j))
            assigned[j] = assigned.get(i, i)
        return sorted(chosen) if sort else chosen
