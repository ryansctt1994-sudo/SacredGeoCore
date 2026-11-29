"""Run the witness in isolation and print its results as JSON on stdout.

``smc`` is blocked from import, so any accidental dependency fails loudly.
"""
import json
import sys

sys.modules["smc"] = None  # type: ignore[assignment]

from .core import _canon, run_all  # noqa: E402
from .extended import run_extended  # noqa: E402

results = run_all()
extra = run_extended()
overlap = set(results) & set(extra)
if overlap:
    raise RuntimeError(f"duplicate witness object ids: {sorted(overlap)}")
results.update(extra)

json.dump(_canon(results), sys.stdout, ensure_ascii=False, sort_keys=True)
