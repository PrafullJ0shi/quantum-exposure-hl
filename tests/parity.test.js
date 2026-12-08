// Run: node tests/parity.test.js   (same cases as tests/test_classify.py)
const assert = require("assert");
const { classify, perpSummary, ledgerEvidence, isEoaCode } = require("../docs/js/classify.js");
const A = "0x" + "11".repeat(20), B = "0x" + "22".repeat(20);
let r = classify({ agents: [{ name: "bot" }], multisig: null });
assert(r.exposure === "exposed" && r.confidence === "proven" && r.control === "key_with_agents");
r = classify({ agents: [], traded: true });
assert(r.exposure === "exposed" && r.confidence === "inferred" && r.control === "key_direct");
r = classify({ agents: [], traded: false, oi: 0, evm_nonce: 0, ledger_signed: 0 });
assert(r.exposure === "none_shown");
r = classify({ agents: [], evm_nonce: 3 }); assert(r.confidence === "proven" && r.evidence.includes("hyperevm_tx"));
r = classify({ evm_code: "0x6080604052", evm_nonce: 1 }); assert(r.exposure === "not_a_key" && r.control === "contract");
assert(isEoaCode("0xef0100" + "ab".repeat(20)) && !isEoaCode("0x6080") && isEoaCode("0x"));
assert(classify({ role: "vault" }).exposure === "not_a_key" && classify({ role: "subAccount" }).control === "subaccount");
r = classify({ agents: [], multisig: { threshold: 1 } }); assert(r.control === "multisig" && r.exposure === "exposed");
const s = { marginSummary: { accountValue: "100.5" }, assetPositions: [
  { position: { szi: "2.0", positionValue: "50" } }, { position: { szi: "-1.0", positionValue: "30" } }, { position: { szi: "0.0", positionValue: "0" } }] };
const p = perpSummary(s); assert(p.value === 100.5 && p.oi === 80 && p.long === 50 && p.short === 30 && p.positions === 2);
const l = ledgerEvidence(A, [{ delta: { type: "spotGenesis" } }, { delta: { type: "spotTransfer", user: B, destination: A } },
  { delta: { type: "spotTransfer", user: A, destination: B } }, { delta: { type: "cStakingTransfer" } }, { delta: { type: "mystery" } }]);
assert(l.signed === 2 && l.passive === 2 && l.other[0] === "mystery");
console.log("js parity: ok");
