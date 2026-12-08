import csv, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.report import build_records, aggregate

A, B, C = "0x" + "aa" * 20, "0x" + "bb" * 20, "0x" + "cc" * 20


def state(value, positions):
    return {"marginSummary": {"accountValue": str(value)},
            "assetPositions": [{"position": {"szi": str(s), "positionValue": str(v)}} for s, v in positions]}


def write(d, name, rows):
    with open(os.path.join(d, name), "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def make(d):
    lb = {"leaderboardRows": [
        {"ethAddress": A, "accountValue": "1000", "windowPerformances": [["allTime", {"vlm": "5000", "pnl": "1"}], ["month", {"pnl": "10", "vlm": "1"}]]},
        {"ethAddress": B, "accountValue": "2000000", "windowPerformances": [["allTime", {"vlm": "0", "pnl": "0"}], ["month", {"pnl": "0", "vlm": "0"}]]},
        {"ethAddress": C, "accountValue": "500", "windowPerformances": [["allTime", {"vlm": "0", "pnl": "0"}], ["month", {"pnl": "0", "vlm": "0"}]]},
    ]}
    json.dump(lb, open(os.path.join(d, "lb.json"), "w"))
    with open(os.path.join(d, "cohort.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["address", "tier"]); w.writerows([[A, "verified"], [B, "whales"], [C, "leaderboard"]])
    write(d, "state.jsonl", [{"address": A, "state": state(900, [(1, 4000), (-1, 1000)])},
                              {"address": B, "state": state(0, [])}, {"address": C, "state": state(0, [])}])
    write(d, "evidence.jsonl", [{"address": A, "agents": [{"name": "x"}], "multisig": None},
                                 {"address": B, "agents": [], "multisig": None}])
    write(d, "evm.jsonl", [{"address": B, "nonce": 0, "code": "0x"}])
    write(d, "ledger.jsonl", [{"address": B, "updates": [{"delta": {"type": "spotGenesis"}}, {"delta": {"type": "spotTransfer", "user": C, "destination": B}}]}])


def test_aggregate_by_tier():
    with tempfile.TemporaryDirectory() as d:
        make(d)
        recs = build_records(d, os.path.join(d, "lb.json"), os.path.join(d, "cohort.csv"))
        by = {r["address"]: r for r in recs}
        assert by[A]["exposure"] == "exposed" and by[A]["confidence"] == "proven" and by[A]["oi"] == 5000
        assert by[B]["exposure"] == "none_shown" and by[B]["value"] == 2_000_000   # received only, never signed
        assert by[C]["exposure"] == "none_shown"
        res = aggregate(recs)
        assert res["all"]["wallets"] == 3 and res["all"]["exposed_oi"] == 5000 and res["all"]["oi"] == 5000
        assert res["tiers"]["whales"]["none_shown_value"] == 2_000_000
        assert res["tiers"]["verified"]["proven_wallets"] == 1


def test_herd_tiers_count_as_traded_without_leaderboard_row():
    with tempfile.TemporaryDirectory() as d:
        make(d)
        with open(os.path.join(d, "cohort.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["address", "tier"]); w.writerow([C, "probable"])
        recs = build_records(d, os.path.join(d, "lb.json"), os.path.join(d, "cohort.csv"))
        assert recs[0]["exposure"] == "exposed" and recs[0]["confidence"] == "inferred"
