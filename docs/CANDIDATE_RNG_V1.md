# Candidate deterministic sampling protocol — sgc-sha256-counter-fy/1

**Status: candidate, not adopted for v0.1.** Tracks issue #23.

Python's `random.Random(seed)` gives reproducible runs on tested CPython versions,
but Python does not promise cross-version stability of `random.sample` or
`random.shuffle`. The existing committed receipt RNG and LOOM experimental
snapshots remain unchanged and must **not** be regenerated with this candidate.

## Normative byte and selection rules

1. The seed is an unsigned integer in `[0, 2^128)`, encoded in **16 big-endian
   bytes**. Booleans are not valid seeds.
2. For counter values 0, 1, ... encoded as **8 big-endian bytes**, concatenate
   `b"SGC-RNG-v1\\x00"`, the seed bytes, and the counter bytes. SHA-256 each
   concatenation. Append whole 32-byte digest blocks to a persistent byte
   stream. Reading arbitrary byte counts consumes bytes consecutively.
3. `randbelow(n)` accepts `1 <= n <= 2^64`. Read
   `width = max(1, ceil((bit_length(n))/8))` bytes as an unsigned big-endian
   integer `x`. Set `limit = 256^width - (256^width mod n)`.
   Reject `x >= limit` and consume the next `width` bytes. Otherwise
   return `x mod n`. Do not use float scaling or a built-in RNG.
4. `shuffle(items)` operates on a new list. For descending indices
   `i = length - 1, ..., 1`, swap entries `i` and `randbelow(i+1)`.
5. `sample_range(low,high,k)` samples without replacement from the **inclusive**
   range, using *forward* partial Fisher–Yates with a sparse index map.
   For `i = 0, ..., k-1`: compute `j=i+randbelow(N-i)`, output the
   current value stored at slot `j` (default `j`), then store the former
   value of slot `i` at slot `j`. Add `low` to each output.
   Sorting the final sample is an optional **postselection** action and
   consumes no additional random bytes.
6. Any protocol change — even if statistical properties improve — requires
   a new version, not a modification to `/1`.

The stream is deterministic under this specification and standard SHA-256
behavior. It is **not** intended for generating secret keys, or establishing
that a null model is scientifically well matched.

## Frozen, synthetic reference vectors

With seed `0`, the first 48 stream bytes in hexadecimal are:

```text
303e62ac9a0755c0fb21da124682938bfafbc090e684e7406a4f7706a2b0c2b306bc6906327da91b604556d9ca7e023d
```

With seed `20261130`:

- Consecutive `randbelow` bounds `(3,10,200,5000,2^32,256)` yield
  `[0,9,76,617,4224551805,61]`.
- Shuffling `[1,...,15]` yields
  `[3,8,1,14,12,2,15,9,4,7,11,5,13,6,10]`.
- Selecting 10 values without replacement from 1 through 150 yields,
  in sorted order, `[10,43,67,74,78,97,112,129,142,146]`.

## Historical compatibility and acceptance

For comparison, the original CPython-style
`random.Random(20261130).sample(range(1,151),10)` observed vector is
`[36,150,15,86,90,77,24,44,80,1]`. This **is not** the candidate vector.
It is a regression observation, not an assurance of future stdlib behavior.

Run `python -m unittest tests.test_candidate_sampling_protocol -v`.
CI executes these tests on Python 3.11–3.13.

Before any evidence-bearing adoption:

- Obtain an independent implementation and reference-vector agreement.
- Version and freeze new preregistration parameters: RNG version, null-model
  population, sample count, grammar, test statistic, exclusions and uncertainty.
- Recompute **new** snapshots under separate IDs and label changed streams.
- Preserve historical v0.1 receipts and research outputs byte-for-byte.
- Review statistical justification separately: deterministic sampling cannot
  repair a mismatched null population (#17/#20).

This package is not called by `smc/` or `witness/`, does not establish R2,
and does not change authority O0 or promotion HOLD.
