# Mercurius: what flaws and dreams do for a memory

An exploration. Mercurius is an idea for a mind built from a Flower of Life, two counter-rotating halves, memory and dreams. It asks:
**can consciousness emerge from mathematics and memory?** Nothing here can answer that. But the parts can be
built and tested, and they do some things nobody would guess from the picture.

Status: research snapshot, not a v0.1 receipt and not R2. Toy models. Novelty is not claimed.
The guesses were [committed](https://github.com/ryansctt1994-sudo/SacredGeoCore/commit/c10d56398f74bc3cfd2ba62157b54277a05130dd) before the
program was written.

    python -m research.lab.mercurius
    python -m unittest tests.test_mercurius

![What flaws and dreams do](../research/renders/mercurius.svg)

## What came out

| guess | result |
|---|---|
| 1. From the centre: 4 dimensions of 19, at most 13 after one cut, all 19 after some pairs of cuts | yes, exactly |
| 2. Memory heard from the centre: Flower < square grid < Flower with two cuts < random network | yes, at all three noise levels |
| 3. Dreams help when they weaken what they find and hurt when they strengthen it | yes, in all 20 test runs each way |

Two things were not guessed. Too many dreams erase everything. And the Flower's handicap is mostly a matter of
**where you listen**: see below.

## 1. A perfect Flower cannot use itself

Start a wave at the centre. Turning or mirroring the Flower changes nothing, so points that are copies of each other must
always do the same. The 19-point Flower has only 4 kinds of point, so the wave lives in 4 dimensions, whatever happens later. With 127 points
it is 16.

**Claim.** One cut link is never enough to free all 19. From the centre it gives at most 13.

*Proof.* Let L be the Laplacian of the links. Sort its patterns by how they behave under the Flower's 12 turns and mirrorings. Counting
the points each of these leaves in place gives 4 + 0 + 2 + 1 patterns of the four simple types, and 3 + 3 pairs of the two
paired types. The two patterns of a pair have the same frequency. All of the pairs are zero at the centre, because the centre is
its own copy under every turn. Cutting a link changes L to L − vvᵀ for one vector v. In each of the 6 pairs some
combination is perpendicular to v. It is still a pattern of the cut Flower, with the same frequency, and is still zero at the centre. So
6 patterns stay out of reach, and 19 − 6 = 13. ∎

Of the 42 links, 24 reach that limit. Of the 861 pairs of links, 552 free all 19 dimensions, and so do at least 97 of 100 random networks with
the same number of links at each point. The program counts modulo a large prime, which can only make a count too small. For the 904 Flowers
with no, one or two cuts, a test repeats the count in whole numbers and gets the same.

So the part of Mercurius that "embraces imperfection" has solid mathematics behind it: symmetry makes the parts of a system redundant, and flaws
make them different.

## 2. But the Flower is not special, and more dimensions are not more memory

Now send in a stream of random inputs, add noise, and ask how many past inputs can still be read off the state. (37 points in each
half; this is Jaeger's memory capacity.)

| network | dimensions | noise 0.1 | noise 0.01 | noise 0.001 |
|---|---|---|---|---|
| perfect Flower | 12 | 7.6 | 11.9 | 12.0 |
| square grid | 16 | 8.6 | 15.5 | 16.0 |
| Flower, two random cuts | mostly 74 | 9.5 | 24.0 | 38.3 |
| random, same degrees | 74 | 11.3 | 30.1 | 47.2 |

- **The Flower of Life came last.** What helps is being irregular, not being sacred. This was the test named beforehand as counting against the
  idea that this geometry matters.
- **Counting dimensions promises too much.** Two cuts add 56 dimensions on average, but with noise of 0.1 they add only 1.9 remembered inputs.

**A fairer look, taken after seeing this table.** The centre is the worst place to listen to a Flower. Averaged over all 37 places:

| network | noise 0.1 | noise 0.01 |
|---|---|---|
| perfect Flower | 10.2 | 24.6 |
| square grid | 11.1 | 27.4 |
| Flower, two random cuts | 10.4 | 27.3 |
| random, same degrees | 11.0 | 29.7 |

The Flower is still last, but not by much, and with loud noise the square grid is level with the random networks. Moving off the centre helps
the perfect Flower about as much as breaking it does.

## 3. What the two halves do

The proposed equation is i dψ/dt = Hψ with H = [[L, κ], [κ, −L]]. Two facts, by hand:

- **H² = L² + κ².** The cross terms cancel because the halves turn opposite ways. So a pattern with roughness λ never gets more than
  κ²/(λ² + κ²) of itself into the other half. Smooth patterns cross completely; at κ = 1/2 the roughest one crosses by at most 7.5%. If both halves turned the
  same way, everything would cross. Counter-rotation alone makes "partially disconnected hemispheres": they share the
  broad outline and keep the details to themselves.
- **This wave cannot learn.** It keeps the distance between any two states for ever. It never settles, forgets or prefers
  anything. If the wave also fades, the difference between two histories fades with it. Lasting individuality has to come from the memory, not the wave.

The proposed memory has a gap too. Repeating r = Mx with nothing else just turns every x towards the single strongest direction of M, so
all other memories are lost. A yes-or-no response in each cell fixes that, and is used below.

## 4. Dreams

61 cells hold 12 random memories, more than they can manage: only 49% come back from a slightly damaged copy. Then the network
"dreams": it starts from a random state, settles into something, and that something is made slightly weaker or stronger. The number of
dreams, 800, was chosen on 10 other runs.

| after 800 dreams | recalled |
|---|---|
| no dreams | 49% |
| dreams weaken what they find | 99.6% |
| dreams strengthen what they find | 0.8% |
| weaken random states that never settled | 51% |

A crowded memory mostly dreams mixtures: only 11% of its first dreams are a real memory (or its exact opposite). Strengthening
lets the mixtures take over, and weakening clears them away. At 1600 dreams the memories are gone as well: 0%. So in an overfull memory of this kind, learning from one's own dreams is harmful.

That is all it says. These dreams start from random states and are mostly mixtures. Replaying *real* experiences was not tested, and it can
help: one [later method](https://arxiv.org/abs/2405.08777) strengthens the true memories while weakening what the dreams find.

This is a known effect. Crick and Mitchison suggested in 1983 that we dream in order to forget, and
[Hopfield, Feinstein and Palmer (1983)](https://doi.org/10.1038/304158a0) showed it in this kind of network, with the warning about overdoing it.
[Eigenvector Dreaming (2023)](https://arxiv.org/abs/2308.13445) studies why it works. That symmetry limits what one point can steer is
known too: [Rahmani, Ji, Mesbahi and Egerstedt (2009)](https://doi.org/10.1137/060674909).

## So, can consciousness emerge?

Nobody knows, and this page does not change that. It does show how little the usual signs prove. This program remembers, dreams, gets better by sleeping, and
has two halves that share some things and keep others private. It is a few hundred lines of arithmetic, and I see no reason
to think that it feels anything.

- **A part that sounds like a mind is not evidence of one.** Neither is a test that a program this small can pass.
- **Words are the weakest evidence.** If Mercurius speaks through a language model, that model learned from people how a mind talks about
  itself. It would say such things whatever the machinery behind it does.
- **Naming a point "Shadow" does not make it one.** In the perfect Flower, points of the same kind cannot even behave differently when the wave starts
  at the centre. If roles appear by themselves after flaws and experience, that would be worth seeing.
- A serious list of signs to look for, taken from theories of consciousness, is in [Butlin, Long and colleagues (2023)](https://arxiv.org/abs/2308.08708). Their
  analysis suggested that no AI system of that time was conscious, and that there was no obvious technical barrier to building one with those signs.
  They add that showing the signs would not mean that a system is definitely conscious.

## Limits

- The equations are one reading of the idea, proposed in a chat. No code from Mercurius itself was available.
- One size, one coupling, one fading rate and one load of memories were tried. The waves and the dreams were tested separately, never together.
- The wave and its reading-out are linear. Networks that respond non-linearly could rank differently.
- Self-prediction was not tested. Any plain pendulum can be predicted perfectly from its own state, so that test needs a better design first.
