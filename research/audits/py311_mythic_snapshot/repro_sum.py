"""Minimal reproducer: built-in sum() over floats changed in CPython 3.12.

CPython 3.12 (gh-100425) made sum() of floats use Neumaier compensated
summation. 3.11 and earlier add left-to-right in plain IEEE-754 doubles.
math.fsum() is correctly rounded on every version, so it is the control.
"""
import math, sys
from fractions import Fraction

xs = [0.1] * 10
print(sys.version.split()[0])
print("sum      ", repr(sum(xs)))            # 3.11: 0.9999999999999999  3.12+: 1.0
print("fsum     ", repr(math.fsum(xs)))      # 1.0 everywhere
acc = 0.0
for x in xs:
    acc += x
print("naive    ", repr(acc))                # 0.9999999999999999 everywhere
print("fraction ", float(sum(map(Fraction, xs))))  # 1.0 everywhere (exact, then one rounding)
