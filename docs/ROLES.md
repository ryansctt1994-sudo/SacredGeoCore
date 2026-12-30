# Can points that start the same grow different roles?

An exploration that follows [Mercurius](MERCURIUS.md). It asks whether points that start identical can grow their own lasting roles
from experience, with no point given a name or a job. It was suggested in a review of that page.

Status: research snapshot, not a v0.1 receipt and not R2. A toy model. Novelty is not claimed.
The guesses were [committed](https://github.com/ryansctt1994-sudo/SacredGeoCore/commit/dc1e71996b03f1436df1ce8e240d405be9fd431c) before the program was written. The
[changes to the scoring rules](https://github.com/ryansctt1994-sudo/SacredGeoCore/commit/2d5f33b712923ffa04c461da9b5c64a0d0db72c6) were committed after a trial on three
other worlds and before the comparison.

    python -m research.lab.roles
    python -m unittest tests.test_roles

![Roles decided by place, and roles decided by life](../research/renders/roles.svg)

## The model

- **Shapes.** 37 points: the perfect Flower; the Flower with two random cuts; a random network with the Flower's degrees.
- **Experience.** A world has 8 kinds of event. Each is a random signal of 8 steps sent into the centre of one half and carried by the waves
  of the last page. Then each point hears 4 numbers: the wave at its place in both halves, scaled so that every point is equally loud, plus noise of 0.2.
- **Memory.** Each point has 4 weights, the same for all at the start. Its response is r = max(0, w·x). It learns by w ← w + 0.05·r·x, then
  w is scaled back to length 1.
- **Competition** (in some arms). A point learns only if its response, less a handicap, is no lower than any linked neighbour's. The handicap
  rises when it wins and falls when it loses, so that everybody wins about one time in six.
- **A life** is 2000 random events. Each world is lived three times, with different events and noise. 20 worlds.

A point's *role* is how much more or less than usual it answers each of the 8 events. A role is **fated** if the point has the same role in
another life in the same world: then its place decided it. **Individuality** is how lasting the role is (from half-life to the end), less how
fated it is. It is high only for roles that last *and* could have turned out otherwise.

## What came out

A guess holds if it is seen in at least 16 of 20 worlds in every shape.

| guess | worlds | verdict |
|---|---|---|
| 1. With competition, a change of 10⁻¹² in one weight breaks the perfect symmetry | 20 | **holds**, with a twist |
| 2. Learning without competition gives no individuality (mean below 0.1) | means 0.06, 0.04, 0.00 | **holds** |
| 3. Competition gives more individuality than learning alone | 10, 16, 13 | **fails** |
| 4. Flaws make roles more fated: the perfect Flower beats the one with two cuts | 8 | **fails** |
| 5. Reset points grow back into their own old role | 14 | **fails** |
| 6. Competition helps to tell events apart | 18, 18, 18 | **holds** |

Means over 20 worlds, with learning and competition:

| shape | fated | individuality | events told apart (no learning, learning, competition) |
|---|---|---|---|
| perfect Flower | 0.88 | 0.08 | 57%, 68%, 73% |
| Flower, two cuts | 0.88 | 0.08 | 58%, 70%, 74% |
| random, same degrees | 0.91 | 0.03 | 62%, 75%, 78% |

**Place decides almost everything.** In every shape and arm a role is at least 85% fated. A point becomes what its place lets it hear.
Competition makes roles a little more individual and more useful, but not reliably the former. Two cuts make no difference at all, and the random network
is the most fated.

**Symmetry cannot be learned away, and only twins can break it.** Without noise, the 37 points of the perfect Flower are 6 kinds, and
learning alone leaves 6 kinds for ever, nudged or not. With competition a nudge splits them, to as many as 28 different points. But
only a nudge to 2 of the 6 kinds works: the kinds whose points are linked to a copy of themselves. A nudge elsewhere
dies out. Two identical neighbours competing for the same thing is what turns a tiny difference into a different role.

## Added after seeing the results: what if every point hears the same?

If place decides the role, take place away. In 20 new worlds (21–40), every point of the perfect Flower heard the wave from one and the
same place, drawn at random.

| with competition | fated | individuality | events told apart |
|---|---|---|---|
| each point hears its own place | 0.79 | 0.14 | 74% |
| all hear the same place | 0.32 | **0.43** | 57% |

Individuality rose in all 20 worlds. Learning without competition stayed at 0.00. The price is skill: the points told events apart less well.
The picture shows one world: with their own place, most points find the same favourite event in each life. With the same place, more than half
change. Reset points still did not reliably grow back into their old roles (12 of 20).

(The two sets of worlds differ: with their own place, worlds 21–40 have individuality 0.14, worlds 1–20 have 0.08.)

## What it means for Mercurius

- In this model a part's character comes **mostly from where it sits**, not from what it went through. That is closer to
  an organ than to a personality.
- **Individual roles need two things: identical neighbours that compete, and the same input for all.** They come at a cost in skill. A system whose
  parts each hear something different gets useful parts that are fated, not free.
- The Flower's symmetry neither helps nor hurts here. Twins that compete matter; the sacred shape does not.
- Nothing here bears on whether anything is felt. Names such as "Shadow" could still be given *after* a run, to roles that keep coming back. In this model,
  those would be roles of places.

## Limits

- One model of learning, one kind of competition, one size, 8 kinds of event. A different learning rule could find very different answers.
- Roles are measured only by response to 8 events. "Lasting" is from half a life to a full one, not longer.
- Guess 5 and the regrowth test use only 9 reset points per world, so they are noisy.
- The comparison of same and own place was not guessed beforehand, and was run on new worlds for that reason.
