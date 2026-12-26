"""A walk through the Flower of Life, as music.

    python -m research.lab.flower_song            # print the walk and the chords
    python -m research.lab.flower_song FILE.wav   # write the piece (stereo, about a minute)
    python -m research.lab.flower_song --score    # rewrite the picture of the walk

The melody walks once round rings 3, 4, 5 and 6 of the triangular grid and back in again, always
stepping to a neighbouring point.  Pitch: squared distance from the centre times 27.5 Hz.
Left and right in the speakers: left and right in the figure.  Under it are slow chords from the
same numbers.  Even the overtones (1, 3, 4, 7) belong to the grid, because squared distances of
this grid multiply to squared distances.  So no two notes, and no two overtones, are ever an
octave, a fifth or a major third apart.  See docs/SOUND_AND_LINE.md.
"""
from __future__ import annotations

import sys
import wave
from array import array
from math import cos, exp, pi, sin, sqrt
from pathlib import Path

from research.lab.explorations import norm

SCORE = Path(__file__).resolve().parents[1] / "renders" / "flower_song.svg"
RATE, BASE, BEAT = 44100, 27.5, 0.36
OVERTONES = ((1, 1.0), (3, 0.16), (4, 0.10), (7, 0.035))
TURN = ((-1, 1), (-1, 0), (0, -1), (1, -1), (1, 0), (0, 1))
# two chords for each ring: one for the first half of the walk round it, one for the second
CHORDS = {3: ((3, 7, 9, 12), (4, 7, 9, 13)), 4: ((3, 9, 12, 16), (4, 12, 16, 21)),
          5: ((7, 12, 16, 21), (4, 13, 19, 21)), 6: ((3, 9, 12, 21), (7, 21, 28, 36))}
LAST = (4, 12, 16, 28)


def ring(n):
    """The 6n points of ring n in order, starting on the right."""
    x, y, out = n, 0, []
    for dx, dy in TURN:
        for _ in range(n):
            out.append((x, y))
            x, y = x + dx, y + dy
    return out


def walk():
    """[(ring, point)]: out through rings 3 to 6, then in through 5, 4 and 3.  Each ring is
    closed before stepping to the next, so every step is to a neighbouring point."""
    return [(n, p) for n in (3, 4, 5, 6, 5, 4, 3) for p in ring(n) + [(n, 0)]]


def events():
    """(melody, chords, length): melody is (time, number, pan), chords are (time, seconds, numbers)."""
    melody, chords, t, start = [], [], 4.0, 4.0
    chords.append((0.0, 6.0, CHORDS[3][0]))
    steps = walk()
    for k, (n, (x, y)) in enumerate(steps):
        near_end = max(0, k - len(steps) + 12) / 12      # slow down at the end
        melody.append((t, norm(x, y), (x + y / 2) / 6))
        t += BEAT * (1 + near_end) * 3 / n if n > 3 else BEAT * (1 + near_end)
        if k + 1 == len(steps) or steps[k + 1][0] != n:
            half = (t - start) / 2
            chords += [(start, half + 1.5, CHORDS[n][0]), (start + half, half + 1.5, CHORDS[n][1])]
            start = t
    melody.append((t, 16, 0.0))
    chords.append((t, 8.0, LAST))
    return melody, chords, t + 9.0


def bell(number):
    """One struck note.  Higher notes ring for less time."""
    ring_time = 2.6 / number ** .25
    size, out = int(min(3.0, 3.2 * ring_time) * RATE), None
    out = [0.0] * size
    for m, weight in OVERTONES:
        step, fade = 2 * pi * BASE * number * m / RATE, m ** .5 / ring_time / RATE
        if BASE * number * m < 9000:
            for k in range(size):
                out[k] += weight * exp(-fade * k) * sin(step * k)
    attack, release = int(.008 * RATE), int(.1 * RATE)
    for k in range(attack):
        out[k] *= k / attack
    for k in range(release):
        out[size - 1 - k] *= k / release
    return out


def pad(number, seconds):
    size, step = int(seconds * RATE), 2 * pi * BASE * number / RATE
    edge = size // 3
    out = [sin(step * k) for k in range(size)]
    for k in range(edge):
        w = .5 - .5 * cos(pi * k / edge)
        out[k] *= w
        out[size - 1 - k] *= w
    return out


def render(melody, chords, length):
    size = int(length * RATE)
    sides, bells = ([0.0] * size, [0.0] * size), {}

    def mix(samples, start, left, right):
        at = int(start * RATE)
        for side, gain in zip(sides, (left, right)):
            if gain:
                end = min(size, at + len(samples))
                side[at:end] = [a + gain * b for a, b in zip(side[at:end], samples)]
    for t, number, pan in melody:
        if number not in bells:
            bells[number] = bell(number)
        angle, gain = (pan + 1) * pi / 4, 1.5 / number ** .35
        mix(bells[number], t, gain * cos(angle), gain * sin(angle))
        for echo in (1, 2):                              # softer, and from the other side
            swap = (sin(angle), cos(angle)) if echo % 2 else (cos(angle), sin(angle))
            mix(bells[number], t + echo * 1.5 * BEAT, *(gain * .3 ** echo * g for g in swap))
    for t, seconds, numbers in chords:
        for k, number in enumerate(numbers):
            lean, gain = .5 + .12 * (-1) ** k, .5 / number ** .45
            mix(pad(number, seconds), t, gain * lean, gain * (1 - lean))
    top = max(max(map(abs, side)) for side in sides)
    return [[v / top for v in side] for side in sides]


def save(path, sides):
    data = array("h", (round(28000 * v) for pair in zip(*sides) for v in pair))
    if sys.byteorder == "big":
        data.byteswap()
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


def svg():
    unit, cx, cy = 48, 380, 345
    at = lambda p: (cx + unit * (p[0] + p[1] / 2), cy - unit * p[1] * sqrt(3) / 2)
    out = [(n, p) for n in (3, 4, 5, 6) for p in ring(n)]
    parts = [f'<circle cx="{at((x, y))[0]:.1f}" cy="{at((x, y))[1]:.1f}" r="{unit}"/>'
             for x in range(-6, 7) for y in range(-6, 7) if abs(x + y) <= 6]
    body = ['<g fill="none" stroke="#2f4858" stroke-opacity="0.13">' + "".join(parts) + "</g>",
            '<path d="M' + "L".join("%.1f %.1f" % at(p) for n in (3, 4, 5, 6) for p in ring(n) + [(n, 0)])
            + '" fill="none" stroke="#2f4858" stroke-opacity="0.55" stroke-width="1.6"/>']
    for k, (_, p) in enumerate(out):
        x, y = at(p)
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="hsl({300 * k // len(out)},65%,45%)"/>'
                    f'<text x="{x:.1f}" y="{y + 4.5:.1f}" text-anchor="middle" font-size="13" fill="#fff">{norm(*p)}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 730" width="760" height="730" '
            'font-family="Georgia, serif">\n<title>The walk behind the Flower song</title>\n'
            '<rect width="100%" height="100%" fill="#fbf8f1"/>\n' + "\n".join(body)
            + f'\n<text x="{cx}" y="712" text-anchor="middle" font-size="14" fill="#2f4858">'
            "The score: walk outward ring by ring. Each number is the note, times 27.5 Hz.</text>\n</svg>\n")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) > 1 or argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    melody, chords, length = events()
    if argv == ["--score"]:
        SCORE.write_text(svg(), encoding="utf-8")
    elif argv:
        save(argv[0], render(melody, chords, length))
    for n in (3, 4, 5, 6):
        print(f"ring {n}: one side", *(norm(*p) for p in ring(n)[:n + 1]), "  chords", *CHORDS[n])
    print(len(melody), "melody notes,", round(length, 1), "seconds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
