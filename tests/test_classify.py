import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.classify import classify, perp_summary, ledger_evidence, is_eoa_code

A = "0x" + "11" * 20

def test_agent_means_master_signed():
    r = classify({"address": A, "agents": [{"name": "bot"}], "multisig": None})
    assert r["exposure"] == "exposed" and r["confidence"] == "proven" and r["control"] == "key_with_agents"

def test_trading_without_other_evidence_is_inferred():
    r = classify({"address": A, "agents": [], "traded": True})
    assert (r["exposure"], r["confidence"], r["control"]) == ("exposed", "inferred", "key_direct")

def test_no_signal_is_none_shown():
    r = classify({"address": A, "agents": [], "traded": False, "oi": 0, "evm_nonce": 0, "ledger_signed": 0})
    assert r["exposure"] == "none_shown"

def test_evm_nonce_is_proof():
    r = classify({"address": A, "agents": [], "evm_nonce": 3})
    assert r["confidence"] == "proven" and "hyperevm_tx" in r["evidence"]

def test_contract_has_no_key():
    r = classify({"address": A, "evm_code": "0x6080604052", "evm_nonce": 1})
    assert r["exposure"] == "not_a_key" and r["control"] == "contract"

def test_eip7702_delegation_is_still_a_key():
    assert is_eoa_code("0xef0100" + "ab" * 20)
    assert not is_eoa_code("0x6080")
    assert is_eoa_code("0x")

def test_vault_and_subaccount_are_not_keys():
    assert classify({"address": A, "role": "vault"})["exposure"] == "not_a_key"
    assert classify({"address": A, "role": "subAccount"})["control"] == "subaccount"

def test_multisig_still_exposed_through_original_key():
    r = classify({"address": A, "agents": [], "multisig": {"authorizedUsers": [A], "threshold": 1}})
    assert r["control"] == "multisig" and r["exposure"] == "exposed"

def test_perp_summary():
    s = {"marginSummary": {"accountValue": "100.5"}, "assetPositions": [
        {"position": {"szi": "2.0", "positionValue": "50"}},
        {"position": {"szi": "-1.0", "positionValue": "30"}},
        {"position": {"szi": "0.0", "positionValue": "0"}}]}
    assert perp_summary(s) == (100.5, 80.0, 50.0, 30.0, 2)

def test_ledger_sender_only():
    me = A
    ups = [
        {"delta": {"type": "spotGenesis"}},
        {"delta": {"type": "spotTransfer", "user": "0x" + "22" * 20, "destination": me}},
        {"delta": {"type": "spotTransfer", "user": me, "destination": "0x" + "22" * 20}},
        {"delta": {"type": "cStakingTransfer"}},
        {"delta": {"type": "mystery"}},
    ]
    assert ledger_evidence(me, ups) == (2, 2, ["mystery"])
