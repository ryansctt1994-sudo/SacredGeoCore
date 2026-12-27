"""Check the Lean proofs about E8, above all that the endless E8 Flower cannot bend.

    python -m research.lean.check --toolchain DIR [--cut-only] [--second-checker]

DIR is an unpacked Lean 4 release, with the programs in DIR/bin.  Lean accepts a file with an
unfinished proof and only warns about it, so this compares the axioms behind each result with the
expected list.  --cut-only checks only E8Cut.lean, because the others need a recent Lean.  --second-checker also
passes the finished proofs to nanoda, a checker written separately from Lean's own; it comes with
recent Lean releases.  Any problem ends with exit code 1.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FOLDER = Path(__file__).parent
STANDARD = ("propext", "Classical.choice", "Quot.sound")
CUT = {
    "E8.no_good_cut": STANDARD,
    "E8.every_cut_has_a_bolt": STANDARD,
    "E8.e7_has_a_good_cut": ("propext", "Quot.sound"),
}
WAVES = {
    "Waves.Wave.shift_or_slide": STANDARD,
    "Waves.slide": STANDARD,
    "Waves.same_parity": STANDARD,
    "Waves.e8_only_shifts": STANDARD,
    "Waves.e7_has_a_slide": STANDARD,
    "Waves.e8_has_a_shift": STANDARD,
}
RIGID = {
    "Rigid.e8_rigid": STANDARD,
    "Rigid.rigid_of_odd": STANDARD,
    "Rigid.all_occur": STANDARD,
    "Rigid.good_cut_bends": STANDARD,
}
# In this order, because each file may use the ones before it.
FILES = {"E8Cut": CUT, "Waves": WAVES, "Certificate": {}, "Rigid": RIGID}
MEANING = {
    "E8Cut": "E8 has no good cut",
    "Waves": "every wave is a shift or a slide, and E8 has only shifts",
    "Certificate": "the list of equations used by Rigid.lean can be read",
    "Rigid": "every first-order motion of the endless E8 Flower is sphere-preserving",
}


def expected(results):
    return [f"'{name}' depends on axioms: [{', '.join(axioms)}]" for name, axioms in results.items()]


def problems(code, output, results):
    """What is wrong with one run of Lean on a file; empty if nothing is."""
    found = [] if code == 0 else [f"Lean ended with exit code {code}"]
    if output.splitlines() != expected(results):
        found.append("Lean did not print exactly the expected results:\n" + output.strip()[:3000])
    return found


def run(command, **options):
    done = subprocess.run([str(c) for c in command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, timeout=600, **options)
    return done.returncode, done.stdout


def second_checker(bin_dir, tmp, env, names):
    """Export the finished proofs and let nanoda check them from nothing but the three standard axioms."""
    results = [name for module in names for name in FILES[module]]
    with open(tmp / "export", "w", encoding="utf-8") as file:
        code = subprocess.run([str(bin_dir / "leanexport"), *names, "--", *results],
                              stdout=file, env=env, timeout=600).returncode
    if code:
        return [f"leanexport ended with exit code {code}"]
    (tmp / "config.json").write_text(json.dumps({
        "export_file_path": str(tmp / "export"), "permitted_axioms": list(STANDARD),
        "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True,
        "pp_declars": results, "pp_to_stdout": True, "print_success_message": True,
    }), encoding="utf-8")
    code, out = run([bin_dir / "nanoda_bin", tmp / "config.json"], env=env)
    missing = [name for name in results if not re.search(rf"theorem {re.escape(name)}[ .]", out)]
    if code or missing or "with no errors" not in out:
        return [f"nanoda did not accept the proofs (exit code {code}, missing {missing}):\n{out[:3000]}"]
    print("nanoda:", out.strip().splitlines()[-1])
    return []


def check(bin_dir, names, with_second_checker, folder=FOLDER):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        env = {**os.environ, "LEAN_PATH": str(tmp), "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        for name in names:
            found = problems(*run([bin_dir / "lean", "-o", tmp / f"{name}.olean", folder / f"{name}.lean"], env=env, cwd=folder),
                             FILES[name])
            if found:
                return [f"{name}.lean: {text}" for text in found]
        return second_checker(bin_dir, tmp, env, names) if with_second_checker else []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--toolchain", type=Path, required=True)
    parser.add_argument("--cut-only", action="store_true")
    parser.add_argument("--second-checker", action="store_true")
    args = parser.parse_args(argv)
    bin_dir = args.toolchain.resolve() / "bin"
    names = ["E8Cut"] if args.cut_only else list(FILES)
    try:
        print(run([bin_dir / "lean", "--version"])[1].strip())
        found = check(bin_dir, names, args.second_checker)
    except (OSError, subprocess.SubprocessError) as error:
        found = [f"a program could not be run: {error}"]
    for text in found:
        print("PROBLEM:", text)
    if found:
        return 1
    for name in names:
        print("PASS:", MEANING[name])
    return 0


if __name__ == "__main__":
    sys.exit(main())
