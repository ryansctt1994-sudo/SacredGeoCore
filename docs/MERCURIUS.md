# Mercurius: guesses, written before any code

Question: can consciousness emerge from mathematics and memory? That cannot be tested here. What can be tested is what the
proposed parts do. This version of the page is committed before the program exists; the results will replace it.

## The parts, as proposed

- A Flower of Life: the N = 3k(k+1)+1 centres within k rings, each linked to its nearest neighbours. L is its graph Laplacian.
- Two halves with counter-rotating waves: i dψ/dt = Hψ with H = [[L, κ], [κ, −L]].
- Memory by association: M = Σ x xᵀ.  Dreams: the memory running with no input.

## Worked out by hand, to be checked exactly

- A. H² = L² + κ² on both halves. A pattern with roughness λ (LV = λV) that starts in one half never gets further
  into the other than the share κ²/(λ²+κ²). If both halves turn the same way, every pattern crosses completely.
- B. The equation keeps every distance between states. Alone it cannot settle, forget or learn.
- C. From one point, at most 13 of the 19 dimensions of one half can be reached; from the centre at most 4.
  After cutting one link the centre reaches at most 13. So one flaw is not enough.

## Guesses

1. Some single cut reaches those 13, and some pair of cuts reaches all 19.
2. **The perfect Flower heard from its centre remembers least.** 37 points, both halves, L divided by its mean degree,
   κ = 1/2, one time unit per step, each step multiplied by 0.95, unit input, noise of 0.1, 0.01 and 0.001 added per step.
   Score: Jaeger's memory capacity, computed without simulation. Compared: the Flower; the Flower with two random cuts;
   a square grid of 37 points (x²+y² ≤ 10); random graphs with the Flower's degrees. Order guessed at every noise level:
   Flower < square grid < two cuts < random. With noise 0.1 I expect two cuts to win back less than half of what
   counting dimensions promises.
3. **Dreams help when they weaken what they find, and hurt when they strengthen it.** 61 cells, all linked, ±1 states, 12 random memories
   (more than the usual limit of 0.138 per cell). A dream starts from a random state, settles, and adds ∓0.01·s sᵀ/61.
   Four arms: no dreams; weakening; strengthening; weakening random states that never settled. Score: share of memories
   recovered to 95% from a copy with 10% of cells flipped. The number of dreams is chosen on seeds 1–10 and
   the comparison is made once, on seeds 11–30.

## What would count against the idea that geometry matters

If random graphs with the same degrees do as well or better, the Flower's shape is not what makes memory good.
