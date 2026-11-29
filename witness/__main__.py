"""Run the witness in isolation and print its results as JSON on stdout.

``smc`` is blocked from import, so any accidental dependency fails loudly.
"""
import json
import sys

sys.modules["smc"] = None  # type: ignore[assignment]

from .core import _canon, run_all  # noqa: E402

json.dump(_canon(run_all()), sys.stdout, ensure_ascii=False, sort_keys=True)
