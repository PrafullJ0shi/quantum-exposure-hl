"""Pass 5: for wallets that still show no signature after passes 1 to 4 (and hold at least $10,000),
check for any fill at all, spot included (userFills, weight 20 plus items). The leaderboard's volume
figure is perp only, so a spot-only trader would otherwise look like a holder that never signed.
Usage: python3 scripts/pass5_fills.py PRIVATE_DIR LEADERBOARD_JSON COHORT_CSV"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.hl import Info
from qexp.report import build_records

priv, lbfile, cohort = sys.argv[1:4]
out = os.path.join(priv, "fills.jsonl")
done = set()
if os.path.exists(out):
    for l in open(out):
        try: done.add(json.loads(l)["address"])
        except Exception: pass
cands = [r["address"] for r in build_records(priv, lbfile, cohort) if r["exposure"] == "none_shown" and r["value"] >= 10_000 and r["address"] not in done]
print(len(cands), "candidates", flush=True)
info = Info(150)
with open(out, "a") as f:
    for i, a in enumerate(cands):
        try:
            fills = info.call("userFills", user=a)
        except Exception as e:
            print("fail", a[:10], e, flush=True); continue
        f.write(json.dumps({"address": a, "n_fills": len(fills), "first_time": fills[-1]["time"] if fills else None, "t": int(time.time())}) + "\n"); f.flush()
        if i % 20 == 0: print(i, flush=True)
print("done")
