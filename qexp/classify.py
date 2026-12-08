"""Turn raw public API responses into an exposure record. Pure functions, no network.

Vocabulary (see METHOD.md):
  exposed      the public key behind this address has been revealed by a signature that is
               public. Anyone can read it. A future quantum computer could derive the private
               key from it.
  proven       a direct, checkable trace of a signature by this address's own key (an approved
               agent, a HyperEVM transaction, a multisig conversion, a signed ledger action).
  inferred     the account has traded or holds positions, which cannot happen without a signed
               order, but no single signature is pointed to.
  none_shown   no sign of any signature by this address in the data we read.
  not_a_key    the address is a contract, vault or sub-account. It has no key of its own.
"""

# Ledger deltas that only the account's own key can create (it signed the action).
SIGNED_LEDGER = {
    "withdraw", "accountClassTransfer", "cStakingTransfer", "vaultDeposit", "vaultWithdraw",
    "vaultCreate", "subAccountTransfer", "rewardsClaim", "borrowLend", "deposit",
}
# Ledger deltas that credit an account without its involvement.
PASSIVE_LEDGER = {"spotGenesis", "accountActivationGas", "vaultDistribution", "vaultLeaderCommission", "ledgerLiquidation", "liquidation", "deployGasAuction"}
# Deltas where the sender signs: only counts when this address is the sender.
SENDER_LEDGER = {"send", "spotTransfer", "internalTransfer"}


def perp_summary(state):
    """(perp account value, open interest in USD at mark, long USD, short USD, positions)."""
    ms = state["marginSummary"]
    av = float(ms["accountValue"])
    long_usd = short_usd = 0.0
    n = 0
    for ap in state.get("assetPositions", []):
        p = ap["position"]
        v = float(p["positionValue"])
        if float(p["szi"]) == 0:
            continue
        n += 1
        if float(p["szi"]) > 0:
            long_usd += v
        else:
            short_usd += v
    return av, long_usd + short_usd, long_usd, short_usd, n


def ledger_evidence(address, updates):
    """Count ledger entries that carry a signature from `address` itself.
    Returns (signed_count, passive_count, other_types)."""
    a = address.lower()
    signed = passive = 0
    other = set()
    for u in updates:
        d = u.get("delta", {})
        t = d.get("type")
        if t in SIGNED_LEDGER:
            signed += 1
        elif t in SENDER_LEDGER:
            if str(d.get("user", "")).lower() == a:
                signed += 1
            else:
                passive += 1
        elif t in PASSIVE_LEDGER:
            passive += 1
        else:
            other.add(t)
    return signed, passive, sorted(x for x in other if x)


def is_eoa_code(code):
    """HyperEVM eth_getCode result. Empty, or an EIP-7702 delegation (0xef0100...), means the
    address still has its own key. Anything else is a contract."""
    if code in (None, "0x", "0x0", ""):
        return True
    return code.lower().startswith("0xef0100")


def classify(rec):
    """rec keys (all optional except address):
      value, oi, traded (bool|None), agents (list|None), multisig (obj|None|False for unchecked),
      multisig_checked (bool), role (str|None), evm_nonce (int|None), evm_code (str|None),
      ledger_signed (int|None)
    Returns dict: control, exposure, evidence (list), confidence."""
    ev = []
    role = rec.get("role")
    code = rec.get("evm_code")

    if code is not None and not is_eoa_code(code):
        return {"control": "contract", "exposure": "not_a_key", "evidence": ["contract_code"], "confidence": "proven"}
    if role in ("vault", "subAccount", "agent"):
        return {"control": {"vault": "vault", "subAccount": "subaccount", "agent": "agent"}[role],
                "exposure": "not_a_key", "evidence": ["role:" + role], "confidence": "proven"}

    agents = rec.get("agents") or []
    if agents:
        ev.append("agent_approval")          # approveAgent is signed by the master key
    if rec.get("multisig"):
        ev.append("multisig_conversion")     # ConvertToMultiSigUser was signed by the original key
    if (rec.get("evm_nonce") or 0) > 0:
        ev.append("hyperevm_tx")
    if (rec.get("ledger_signed") or 0) > 0:
        ev.append("signed_ledger_action")
    proven = bool(ev)

    inferred = False
    if not proven and (rec.get("traded") or (rec.get("oi") or 0) > 0):
        inferred = True
        ev.append("trading_history")

    if rec.get("multisig"):
        control = "multisig"
    elif agents:
        control = "key_with_agents"
    elif rec.get("agents") is None:
        control = "key_unchecked"
    else:
        control = "key_direct"

    if proven:
        exposure, conf = "exposed", "proven"
    elif inferred:
        exposure, conf = "exposed", "inferred"
    else:
        exposure, conf = "none_shown", "none"
    return {"control": control, "exposure": exposure, "evidence": ev, "confidence": conf}
