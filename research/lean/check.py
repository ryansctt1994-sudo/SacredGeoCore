"""Check the Lean proof that E8 has no good cut.

    python -m research.lean.check --toolchain DIR [--second-checker]

DIR is an unpacked Lean 4 release, with the programs in DIR/bin.  Lean accepts a file with an
unfinished proof and only warns about it, so this compares the axioms behind each result with the
expected list.  --second-checker also passes the finished proof to nanoda, a checker written
separately from Lean's own; it comes with recent Lean releases.  Any problem ends with exit code 1.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE = Path(__file__).with_name("E8Cut.lean")
STANDARD = ("propext", "Classical.choice", "Quot.sound")
RESULTS = {
    "E8.no_good_cut": STANDARD,
    "E8.every_cut_has_a_bolt": STANDARD,
    "E8.e7_has_a_good_cut": ("propext", "Quot.sound"),
}


def expected():
    return [f"'{name}' depends on axioms: [{', '.join(axioms)}]" for name, axioms in RESULTS.items()]


def problems(code, output):
    """What is wrong with one run of Lean on the file; empty if nothing is."""
    found = [] if code == 0 else [f"Lean ended with exit code {code}"]
    if output.splitlines() != expected():
        found.append("Lean did not print exactly the expected results:\n" + output.strip()[:3000])
    return found


def run(command, **options):
    done = subprocess.run([str(c) for c in command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, timeout=600, **options)
    return done.returncode, done.stdout


def second_checker(bin_dir, source=SOURCE):
    """Export the finished proof and let nanoda check it from nothing but the three standard axioms."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        env = {**os.environ, "LEAN_PATH": str(tmp), "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        code, out = run([bin_dir / "lean", "-o", tmp / "E8Cut.olean", source], env=env)
        if code:
            return [f"Lean could not compile the file:\n{out[:3000]}"]
        with open(tmp / "export", "w", encoding="utf-8") as file:
            code = subprocess.run([str(bin_dir / "leanexport"), "E8Cut", "--", *RESULTS],
                                  stdout=file, env=env, timeout=600).returncode
        if code:
            return [f"leanexport ended with exit code {code}"]
        (tmp / "config.json").write_text(json.dumps({
            "export_file_path": str(tmp / "export"), "permitted_axioms": list(STANDARD),
            "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True,
            "pp_declars": list(RESULTS), "pp_to_stdout": True, "print_success_message": True,
        }), encoding="utf-8")
        code, out = run([bin_dir / "nanoda_bin", tmp / "config.json"], env=env)
    missing = [name for name in RESULTS if f"theorem {name} " not in out]
    if code or missing or "with no errors" not in out:
        return [f"nanoda did not accept the proof (exit code {code}, missing {missing}):\n{out[:3000]}"]
    print("nanoda:", out.strip().splitlines()[-1])
    return []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--toolchain", type=Path, required=True)
    parser.add_argument("--second-checker", action="store_true")
    args = parser.parse_args(argv)
    bin_dir = args.toolchain.resolve() / "bin"
    try:
        print(run([bin_dir / "lean", "--version"])[1].strip())
        found = problems(*run([bin_dir / "lean", SOURCE]))
        if args.second_checker and not found:
            found = second_checker(bin_dir)
    except (OSError, subprocess.SubprocessError) as error:
        found = [f"a program could not be run: {error}"]
    for text in found:
        print("PROBLEM:", text)
    if found:
        return 1
    print("PASS: E8 has no good cut")
    return 0


if __name__ == "__main__":
    sys.exit(main())
