"""Merge pass files, classify, aggregate. Writes data/results.json and data/wallets.csv (short addresses only).
Usage: python3 scripts/aggregate.py PRIVATE_DIR LEADERBOARD_JSON COHORT_CSV VENUE_JSON"""
import csv, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.report import build_records, aggregate, TIERS

priv, lbfile, cohort, venue = sys.argv[1:5]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recs = build_records(priv, lbfile, cohort)
res = aggregate(recs)
v = json.load(open(venue))
res["venue"] = v
res["generated_unix"] = int(time.time())
res["generated_ist"] = time.strftime("%d %b %Y, %H:%M IST", time.localtime())
res["cohort_size"] = len(recs)

def bucket(x):
    return "<$10k" if x < 1e4 else "$10k-100k" if x < 1e5 else "$100k-1M" if x < 1e6 else "$1M-10M" if x < 1e7 else ">$10M"
order = ["<$10k", "$10k-100k", "$100k-1M", "$1M-10M", ">$10M"]
b = {k: {"wallets": 0, "value": 0.0, "oi": 0.0, "exposed": 0, "exposed_oi": 0.0, "not_a_key": 0, "none_shown": 0, "none_shown_value": 0.0} for k in order}
for r in recs:
    k = bucket(max(r["value"], 0))
    b[k]["wallets"] += 1; b[k]["value"] += r["value"]; b[k]["oi"] += r["oi"]
    if r["exposure"] == "exposed": b[k]["exposed"] += 1; b[k]["exposed_oi"] += r["oi"]
    elif r["exposure"] == "not_a_key": b[k]["not_a_key"] += 1
    else: b[k]["none_shown"] += 1; b[k]["none_shown_value"] += r["value"]
res["by_size"] = b
# evidence coverage: how much of the cohort got the agent/multisig pass
cov = [r for r in recs if r["has_evidence_pass"]]
res["evidence_pass"] = {"wallets": len(cov), "value": sum(r["value"] for r in cov), "oi": sum(r["oi"] for r in cov),
                        "value_share": sum(r["value"] for r in cov) / (res["all"]["value"] or 1),
                        "oi_share": sum(r["oi"] for r in cov) / (res["all"]["oi"] or 1)}
# gross notional vs venue: longs plus shorts of cohort vs 2x venue open interest
res["share_of_venue_gross_notional"] = res["all"]["oi"] / (2 * v["venue_open_interest_usd"])
res["exposed_share_of_venue_gross_notional"] = res["all"]["exposed_oi"] / (2 * v["venue_open_interest_usd"])
# who is not exposed / not a key, among large accounts
res["none_shown_large"] = sorted(
    [{"tier": r["tier"], "value": r["value"], "ledger_n": r.get("ledger_n"), "ledger_signed": r.get("ledger_signed"), "evm_nonce": r.get("evm_nonce"),
      "short": r["address"][:6] + "…" + r["address"][-4:]} for r in recs if r["exposure"] == "none_shown" and r["value"] >= 100_000],
    key=lambda x: -x["value"])[:40]
# accounts with no trading history: the ones where "has it ever signed?" is an open question
nh = [r for r in recs if not r["traded"]]
def _v(xs): return sum(r["value"] for r in xs)
nh_ledger = [r for r in nh if "signed_ledger_action" in r["evidence"] and "hyperevm_tx" not in r["evidence"]]
nh_evm = [r for r in nh if "hyperevm_tx" in r["evidence"]]
res["no_history"] = {"wallets": len(nh), "value": _v(nh),
    "signed_ledger_only": len(nh_ledger), "signed_ledger_only_value": _v(nh_ledger),
    "hyperevm_signed": len(nh_evm), "hyperevm_signed_value": _v(nh_evm),
    "not_a_key": sum(1 for r in nh if r["exposure"] == "not_a_key"), "not_a_key_value": _v([r for r in nh if r["exposure"] == "not_a_key"]),
    "none_shown": sum(1 for r in nh if r["exposure"] == "none_shown"), "none_shown_value": _v([r for r in nh if r["exposure"] == "none_shown"])}
os.makedirs(os.path.join(root, "data"), exist_ok=True)
json.dump(res, open(os.path.join(root, "data", "results.json"), "w"), indent=1)
with open(os.path.join(root, "data", "wallets.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["address_short", "tier", "account_value_usd", "open_interest_usd", "long_usd", "short_usd", "control", "exposure", "confidence", "evidence", "agents_now", "hyperevm_txs", "role"])
    for r in sorted(recs, key=lambda r: -r["oi"]):
        w.writerow([r["address"][:6] + "…" + r["address"][-4:], r["tier"], round(r["value"], 2), round(r["oi"], 2), round(r["long"], 2), round(r["short"], 2),
                    r["control"], r["exposure"], r["confidence"], "|".join(r["evidence"]), r.get("n_agents", ""), r.get("evm_nonce", ""), r.get("role") or ""])
print(json.dumps({k: res["all"][k] for k in ("wallets", "value", "oi", "exposed_wallets", "exposed_value", "exposed_oi", "proven_wallets", "inferred_wallets", "none_shown_wallets", "not_a_key_wallets")}, indent=1))
print("coverage", res["evidence_pass"])
