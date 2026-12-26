# What the Flower can sing, and figures made of one line

An exploratory page: research snapshot, not a receipt and not R2. Novelty is not claimed, and nothing here is
about healing or intent.

    python -m research.lab.sound_and_line

## One line

![One line each](../research/renders/one_line.svg)

**The whole Sri Yantra can be drawn as one closed line that never crosses itself. So can the Flower of Life.**

The reason is general. A figure made of closed shapes has an even number of line ends at every point. If it is also
connected, it can always be drawn this way (a known fact about plane graphs). Nine triangles qualify, and so do 19 circles.

**Metatron's Cube cannot.** It is made of open lines, and its six outermost points each have an odd number of ends.
It needs at least three separate strokes.

## Sound

Let a wave's frequency be proportional to a squared distance between points of a grid, as for a quantum particle in a
box. Which intervals can a grid play?

| grid | plays | cannot play |
|---|---|---|
| squares | octave, major third, whole tone | fifth, fourth, minor third, harmonic seventh |
| rectangles 1 : √2 (paper sizes) | octave, fifth, fourth, whole tone | thirds, harmonic seventh |
| triangles (the Flower) | fourth, harmonic seventh | octave, fifth, thirds, whole tone |
| rectangles 1 : √5 | fifth, both thirds | octave, fourth, whole tone, harmonic seventh |

- **The Flower can never play an octave.** No squared distance in it is twice another.
- **The 1 : √5 rectangle holds a major chord.** Double the short side, the long side and the diagonal have squares
  4, 5 and 6. No flatter grid of the form 1 : √d (d whole and squarefree) does this.
- To get the octave as well, d must go up to 71.
- In a cubic grid in three dimensions every whole-number ratio appears, by Legendre's three-square theorem.

Because 5 is blocked in the triangular grid, its distances never have the ratio √5 : 1, and it has no major third. The
golden ratio itself is a different matter: it is never a ratio of distances in any of these grids, because their squared
distances are whole numbers and φ² is irrational.

### Listen

    python -m research.lab.grid_sounds some_folder

This writes one WAV file per grid, and one with all four in a row. The audio is not stored in the repository. Each
file has three parts:

1. the grid's squared distances up to 16, as notes from low to high, at 110 Hz times the squared distance;
2. all of them together, with distances shared by more points louder;
3. a short chord that belongs to that grid, starting from 220 Hz: 4:5:8 for squares, 2:3:4 for paper
   rectangles, 3:4:7 for the Flower and the major chord 4:5:6 for 1 : √5.

The tones are bare sine waves. Real instruments add overtones, including octaves and fifths, which would put back exactly
the notes the Flower does not have. The Flower does have *double* octaves (1, 4, 16), so listen for a gap
where the single octave should be. The choice of chords, loudness and range is taste, not mathematics.

### A song made only of the Flower

    python -m research.lab.flower_song song.wav

![The score](../research/renders/flower_song.svg)

A one-minute piece. It walks once round rings 3, 4, 5 and 6 of the Flower's grid and back in, always to a neighbouring
point. The pitch is the squared distance from the centre, and left and right are left and right in the figure. Because
the Flower has six-fold symmetry, each ring is one short phrase heard six times.

- **The instrument is made of the Flower too.** Its overtones are 1, 3, 4 and 7. Squared distances in this grid multiply to
  squared distances, so overtones never leave the grid, and no two sounds are ever an octave, a fifth or a major third apart.
- **Its familiar chords stand upside down.** A chord built on a fifth is impossible, but turned over, so that the fifth
  becomes a fourth, it can fit: 7:9:12 is the minor-like chord 6:7:9, and 21:28:36 is the major-like chord 14:18:21.
- The four rings hold 18 + 24 + 30 + 36 = 108 points, the number of beads on a traditional prayer string. The rings were
  picked for their pitch range, so this is a coincidence, and a good example of how easily such things turn up.

The route comes from the geometry. The tempo, chords and loudness are choices.

## Opinions

- The figures people call images of unity, the Flower and the Sri Yantra, really are one line. The one that is a web of
  connections between separate points is not. That may be chance, but the distinction is real.
- Each grid has its own voice, set by which primes it lets in. That seems a better meaning for "sacred ratio" than
  hunting for one number everywhere.
