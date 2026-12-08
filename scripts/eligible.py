"""List addresses worth the heavier evidence calls, largest first.
Eligible: account value >= $10k (leaderboard figure, or perps value if not on the board) or any open interest.
Writes a CSV: address,tier,value,oi"""
import csv, json, sys

cohort, state, lbfile, out = sys.argv[1:5]
lb = {r["ethAddress"].lower(): float(r["accountValue"]) for r in json.load(open(lbfile))["leaderboardRows"]}
tier = {r["address"]: r["tier"] for r in csv.DictReader(open(cohort))}
rows = []
for l in open(state):
    o = json.loads(l); s = o["state"]; a = o["address"]
    perp = float(s["marginSummary"]["accountValue"])
    oi = sum(float(p["position"]["positionValue"]) for p in s["assetPositions"])
    val = max(lb.get(a, 0.0), perp)
    if val >= 10_000 or oi > 0:
        rows.append((a, tier[a], val, oi))
rows.sort(key=lambda r: max(r[2], r[3]), reverse=True)
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["address", "tier", "value", "oi"])
    w.writerows(rows)
print(len(rows), "eligible of", len(tier))
