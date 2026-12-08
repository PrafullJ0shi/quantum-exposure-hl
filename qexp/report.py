"""Merge the pass files into per-wallet records and aggregate by tier. Offline, deterministic."""
import csv, json, os
from .classify import classify, perp_summary, ledger_evidence

TIERS = ["verified", "probable", "leaderboard", "whales"]


def _jsonl(path):
    out = {}
    if os.path.exists(path):
        for l in open(path):
            try:
                o = json.loads(l); out[o["address"]] = o
            except Exception:
                pass
    return out


def build_records(private_dir, lbfile, cohort_csv):
    lb = {}
    for r in json.load(open(lbfile))["leaderboardRows"]:
        w = dict(r["windowPerformances"])
        lb[r["ethAddress"].lower()] = {"value": float(r["accountValue"]), "vlm_all": float(w["allTime"]["vlm"]), "pnl_month": float(w["month"]["pnl"])}
    state = _jsonl(os.path.join(private_dir, "state.jsonl"))
    ev = _jsonl(os.path.join(private_dir, "evidence.jsonl"))
    evm = _jsonl(os.path.join(private_dir, "evm.jsonl"))
    led = _jsonl(os.path.join(private_dir, "ledger.jsonl"))
    fil = _jsonl(os.path.join(private_dir, "fills.jsonl"))
    recs = []
    for row in csv.DictReader(open(cohort_csv)):
        a = row["address"]
        if a not in state:
            continue
        perp, oi, lg, sh, npos = perp_summary(state[a]["state"])
        l = lb.get(a)
        value = max(l["value"], perp) if l else perp
        traded = bool(l and l["vlm_all"] > 0) or npos > 0 or row["tier"] in ("verified", "probable")  # herd screens need a trade record
        r = {"address": a, "tier": row["tier"], "value": value, "perp_value": perp, "oi": oi, "long": lg, "short": sh,
             "n_pos": npos, "traded": traded, "on_leaderboard": bool(l)}
        e = ev.get(a)
        if e:
            r["agents"] = e["agents"] or []
            r["n_agents"] = len(r["agents"])
            r["multisig"] = e["multisig"]
            r["role"] = (e.get("role") or {}).get("role") if e.get("role") else None
        else:
            r["agents"] = None
        m = evm.get(a)
        if m:
            r["evm_nonce"] = m["nonce"]; r["evm_code"] = m["code"]
        g = led.get(a)
        if g:
            s, p, other = ledger_evidence(a, g["updates"])
            r["ledger_signed"], r["ledger_passive"], r["ledger_n"] = s, p, len(g["updates"])
        f = fil.get(a)
        if f:
            r["fills_n"] = f["n_fills"]
            if f["n_fills"] > 0:
                r["traded"] = True   # any fill, spot included, needs a signed order
        r.update(classify(r))
        r["has_evidence_pass"] = e is not None
        recs.append(r)
    return recs


def _agg(rows):
    def s(f, key):
        return sum(r[key] for r in rows if f(r))
    exp = lambda r: r["exposure"] == "exposed"
    prov = lambda r: r["exposure"] == "exposed" and r["confidence"] == "proven"
    inf = lambda r: r["exposure"] == "exposed" and r["confidence"] == "inferred"
    nok = lambda r: r["exposure"] == "not_a_key"
    non = lambda r: r["exposure"] == "none_shown"
    allr = lambda r: True
    ctl = {}
    for r in rows:
        ctl[r["control"]] = ctl.get(r["control"], 0) + 1
    return {
        "wallets": len(rows),
        "wallets_with_value_or_oi": sum(1 for r in rows if r["value"] >= 10_000 or r["oi"] > 0),
        "value": s(allr, "value"), "oi": s(allr, "oi"),
        "exposed_wallets": sum(1 for r in rows if exp(r)),
        "exposed_value": s(exp, "value"), "exposed_oi": s(exp, "oi"),
        "proven_wallets": sum(1 for r in rows if prov(r)), "proven_value": s(prov, "value"), "proven_oi": s(prov, "oi"),
        "inferred_wallets": sum(1 for r in rows if inf(r)), "inferred_value": s(inf, "value"), "inferred_oi": s(inf, "oi"),
        "not_a_key_wallets": sum(1 for r in rows if nok(r)), "not_a_key_value": s(nok, "value"), "not_a_key_oi": s(nok, "oi"),
        "none_shown_wallets": sum(1 for r in rows if non(r)), "none_shown_value": s(non, "value"), "none_shown_oi": s(non, "oi"),
        "control": ctl,
        "with_agents": sum(1 for r in rows if r.get("n_agents")),
        "multisig": sum(1 for r in rows if r.get("multisig")),
        "hyperevm_signed": sum(1 for r in rows if (r.get("evm_nonce") or 0) > 0),
    }


def aggregate(recs):
    out = {"all": _agg(recs), "tiers": {t: _agg([r for r in recs if r["tier"] == t]) for t in TIERS}}
    top = sorted(recs, key=lambda r: r["oi"], reverse=True)
    tot = sum(r["oi"] for r in recs) or 1
    out["concentration"] = {"top10_oi_share": sum(r["oi"] for r in top[:10]) / tot, "top50_oi_share": sum(r["oi"] for r in top[:50]) / tot}
    return out
