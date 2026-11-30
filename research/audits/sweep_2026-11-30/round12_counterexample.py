"""Real-interpreter confirmation: loom-bridge mythic run() with the selected-arm
seed and trial count changed to (113, 200).  Run under 3.11 and 3.12+, compare."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from research.lab import mythic_compression_demo as m
seed, trials = int(sys.argv[2]), int(sys.argv[3])
spec = json.loads(m.PREREG.read_text())
spec["transmission"]["trial_seed_selected"] = seed
spec["transmission"]["trials"] = trials
p = Path(tempfile.mkdtemp()) / "prereg.json"; p.write_text(json.dumps(spec))
m.PREREG = p
r = m.run()
print(json.dumps({"python": sys.version.split()[0], "selected": r["salience_selected"], "neutral_precision": r["neutral"]["precision"]}, sort_keys=True))
