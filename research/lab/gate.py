"""How every program in this folder ends: print, then succeed and save only if its own conditions hold."""
import sys


def finish(text, problems, save=None):
    """Print the result.  With problems: name them, save nothing, return 1.  Otherwise save (if asked), return 0."""
    print(text, end="")
    if problems:
        for problem in problems:
            print("FAILED:", problem, file=sys.stderr)
        return 1
    if save:
        save()
    return 0


def not_pass(doc):
    """Problems of a result that carries its own verdict."""
    return [] if doc.get("status") == "PASS" else ["status is not PASS"]


def unmet(conditions):
    """Names of the conditions that are not exactly True."""
    return [name for name, holds in conditions.items() if holds is not True]
