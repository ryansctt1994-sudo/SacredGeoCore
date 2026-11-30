"""Where does the symbolic palette's coverage sit in its own null distribution,
and does the 369/432 conclusion survive alternate (equally defensible) frames?"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from research.lab.numeric_symbolism_demo import reachable
spec = json.loads((Path(sys.argv[1])/"data/prereg_numeric_symbolism_demo.json").read_text())
pal = spec["symbolic_palette"]; obs = reachable(pal, 500, 1000)
print("palette coverage", len(obs), "369" , 369 in obs, "432", 432 in obs)
def null(frame, trials=200, seed=20261130, size=10, maxabs=1000, filt=None):
    rng = random.Random(seed); cov=[]; h369=h432=both=0
    while len(cov) < trials:
        s = sorted(rng.sample(range(frame[0], frame[1]+1), size))
        if filt and not filt(s): continue
        r = reachable(s, 500, maxabs); cov.append(len(r))
        a, b = 369 in r, 432 in r; h369+=a; h432+=b; both+=a and b
    ge = sum(c >= len(obs) for c in cov)
    return dict(frame=frame, mean=sum(cov)/len(cov), max=max(cov), p_cov_ge_obs=f"{ge+1}/{len(cov)+1}", h369=h369, h432=h432, both=both)
print("prereg frame", null((1,150)))
for fr in [(1,100),(1,200),(1,300)]: print("alt frame", null(fr))
# palette is 6/10 multiples of 3; matched control: same number of multiples of 3
k3 = sum(x%3==0 for x in pal)
print("multiples-of-3 in palette:", k3)
print("matched mod-3 frame 1..150", null((1,150), filt=lambda s: sum(x%3==0 for x in s)==k3))
