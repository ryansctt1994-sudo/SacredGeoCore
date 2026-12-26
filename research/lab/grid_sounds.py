"""Hear the grids: turns squared distances into pure tones.

    python -m research.lab.grid_sounds            # print the notes of each grid
    python -m research.lab.grid_sounds FOLDER     # write one WAV per grid, and all in a row

Every file has three parts: the grid's squared distances 1, ... as notes from low to high,
all of them together, and a short chord that belongs to that grid.  A tone's frequency is
110 Hz times the squared distance.  Tones are bare sine waves: any overtone would add octaves
and fifths that some grids do not have.  See docs/SOUND_AND_LINE.md.
"""
from __future__ import annotations

import sys
import wave
from array import array
from collections import Counter
from math import cos, isqrt, pi, sin, sqrt
from pathlib import Path

RATE, BASE, TOP = 44100, 110.0, 16
# name: (squared distance as a function of two whole steps, chord as a ratio of squared distances)
GRIDS = {
    "1_squares": (lambda x, y: x * x + y * y, (4, 5, 8)),
    "2_paper_rectangles": (lambda x, y: x * x + 2 * y * y, (2, 3, 4)),
    "3_flower_of_life": (lambda x, y: x * x + x * y + y * y, (3, 4, 7)),
    "4_root5_rectangles": (lambda x, y: x * x + 5 * y * y, (4, 5, 6)),
}


def shells(form, top=TOP):
    """{squared distance: number of grid points at that distance}, up to top."""
    reach = 2 * isqrt(top) + 2
    span = range(-reach, reach + 1)
    count = Counter(form(x, y) for x in span for y in span)
    return {n: count[n] for n in sorted(count) if 0 < n <= top}


def tones(parts, seconds):
    """A mix of sine waves, given as (frequency, weight), fading in and out.  Peak is at most 1."""
    total, size = sum(w for _, w in parts), int(seconds * RATE)
    attack, release = int(.02 * RATE), int(.35 * seconds * RATE)
    out = [0.0] * size
    for f, w in parts:
        step, w = 2 * pi * f / RATE, w / total
        for k in range(size):
            out[k] += w * sin(step * k)
    for k in range(size):
        rise = min(1.0, k / attack)
        fall = min(1.0, (size - 1 - k) / release)
        out[k] *= (0.5 - 0.5 * cos(pi * rise)) * (0.5 - 0.5 * cos(pi * fall))
    return out


def loudness(n):
    """Higher tones sound louder, so they are turned down a little."""
    return 1 / sqrt(n)


def piece(name):
    form, chord = GRIDS[name]
    notes, rest = shells(form), [0.0] * int(.25 * RATE)
    out = []
    for n in notes:
        out += [v * loudness(n) ** .5 for v in tones([(BASE * n, 1)], .45)]
    out += rest + tones([(BASE * n, count * loudness(n)) for n, count in notes.items()], 3.0)
    out += rest + tones([(220.0 * n / chord[0], loudness(n / chord[0])) for n in chord], 3.5)
    return out


def save(path, samples):
    data = array("h", (round(26000 * v) for v in samples))
    if sys.byteorder == "big":
        data.byteswap()
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) > 1 or argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    for name, (form, chord) in GRIDS.items():
        print(name, "notes", *shells(form), "  chord", ":".join(map(str, chord)))
    if argv:
        folder, tour = Path(argv[0]), []
        folder.mkdir(parents=True, exist_ok=True)
        for name in GRIDS:
            samples = piece(name)
            save(folder / f"{name}.wav", samples)
            tour += samples + [0.0] * int(.9 * RATE)
        save(folder / "all_four_in_a_row.wav", tour)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
