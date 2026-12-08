"""Venue-wide context numbers: total open interest across the main perp dex (metaAndAssetCtxs)
and the leaderboard's total account value. Writes JSON."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.hl import Info

lbfile, out = sys.argv[1:3]
meta, ctxs = Info(200).call("metaAndAssetCtxs")
oi = sum(float(c["openInterest"]) * float(c["markPx"]) for c in ctxs)
rows = json.load(open(lbfile))["leaderboardRows"]
vals = sorted((float(r["accountValue"]) for r in rows), reverse=True)
json.dump({
    "t": int(time.time()),
    "venue_open_interest_usd": oi,
    "n_assets": len(meta["universe"]),
    "leaderboard_accounts": len(rows),
    "leaderboard_value_usd": sum(vals),
    "leaderboard_value_ge_10k_n": sum(1 for v in vals if v >= 10_000),
    "leaderboard_value_ge_10k_usd": sum(v for v in vals if v >= 10_000),
}, open(out, "w"), indent=1)
print(open(out).read())
