import contextlib
import io
import tempfile
import unittest
import wave
from array import array
from fractions import Fraction as F
from math import cos, hypot, pi, sin
from pathlib import Path

from research.lab import grid_sounds as gs
from research.lab.sound_and_line import can_sing


def strength(samples, f):
    step = 2 * pi * f / gs.RATE
    return 2 * hypot(sum(v * cos(step * k) for k, v in enumerate(samples)),
                     sum(v * sin(step * k) for k, v in enumerate(samples))) / len(samples)


class TestNotes(unittest.TestCase):
    def test_shells(self):
        self.assertEqual(gs.shells(gs.GRIDS["3_flower_of_life"][0]), {1: 6, 3: 6, 4: 6, 7: 12, 9: 6, 12: 6, 13: 12, 16: 6})
        self.assertEqual(gs.shells(gs.GRIDS["1_squares"][0], 5), {1: 4, 2: 4, 4: 4, 5: 8})

    def test_chords_belong_to_their_grid(self):
        for d, name in ((1, "1_squares"), (2, "2_paper_rectangles"), (3, "3_flower_of_life"), (5, "4_root5_rectangles")):
            form, chord = gs.GRIDS[name]
            self.assertTrue(set(chord) <= set(gs.shells(form)), name)
            self.assertTrue(all(can_sing(d, F(n, chord[0])) for n in chord))

    def test_flower_has_no_octave_or_fifth(self):
        notes = list(gs.shells(gs.GRIDS["3_flower_of_life"][0], 200))
        self.assertFalse({F(a, b) for a in notes for b in notes} & {F(2), F(3, 2), F(5, 4)})


class TestSound(unittest.TestCase):
    def test_tones_are_where_they_should_be(self):
        sound = gs.tones([(330, 1), (440, 1), (770, 1)], .25)
        self.assertLessEqual(max(map(abs, sound)), 1)
        for f in (330, 440, 770):
            self.assertGreater(strength(sound, f), .15)
        for f in (550, 660, 880):
            self.assertLess(strength(sound, f), .01)

    def test_file_is_playable(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "x.wav"
            gs.save(path, gs.tones([(440, 1)], .1))
            with wave.open(str(path)) as f:
                self.assertEqual((f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()), (1, 2, 44100, 4410))
                self.assertLess(max(map(abs, array("h", f.readframes(4410)))), 32767)

    def test_listing(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(gs.main([]), 0)
        self.assertIn("3_flower_of_life notes 1 3 4 7 9 12 13 16", out.getvalue())


if __name__ == "__main__":
    unittest.main()
