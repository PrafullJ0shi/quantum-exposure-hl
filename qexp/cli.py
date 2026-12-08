"""Check one address from the command line. Read-only.   python3 -m qexp.cli 0xADDRESS"""
import json, re, sys
from .hl import Info, Evm
from .classify import classify, perp_summary, ledger_evidence


def check(addr):
    a = addr.strip().lower()
    if not re.fullmatch(r"0x[0-9a-f]{40}", a):
        raise SystemExit("Not a 42-character 0x address. Paste a public address only, never a key or seed phrase.")
    info, evm = Info(300), Evm(60)
    state = info.state(a)
    agents = info.agents(a)
    multisig = info.multisig(a)
    rl = info.rate_limit(a)
    role = (info.role(a) or {}).get("role")
    ledger, start = [], 0
    for _ in range(3):
        page = info.call("userNonFundingLedgerUpdates", user=a, startTime=start)
        ledger += page
        if len(page) < 500:
            break
        start = page[-1]["time"] + 1
    nonce, code = evm.nonce_and_code(a)
    fills = info.call("userFills", user=a)
    perp, oi, lg, sh, npos = perp_summary(state)
    signed, passive, other = ledger_evidence(a, ledger)
    c = classify({"address": a, "agents": agents, "multisig": multisig, "role": role, "evm_nonce": nonce, "evm_code": code,
                  "ledger_signed": signed, "traded": float(rl["cumVlm"]) > 0 or npos > 0 or len(fills) > 0, "oi": oi})
    return {"address": a, **c, "perp_account_value": perp, "open_interest": oi, "positions": npos, "all_time_volume": float(rl["cumVlm"]), "recent_fills": len(fills),
            "agents_now": len(agents or []), "multisig": bool(multisig), "role": role, "hyperevm_txs": nonce,
            "ledger_entries": len(ledger), "ledger_signed": signed, "ledger_unclassified": other}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(check(sys.argv[1]), indent=2))
