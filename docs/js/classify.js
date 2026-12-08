/* Port of qexp/classify.py. Same rules, same words. No network here. */
(function (root) {
  var SIGNED_LEDGER = ["withdraw", "accountClassTransfer", "cStakingTransfer", "vaultDeposit", "vaultWithdraw",
    "vaultCreate", "subAccountTransfer", "rewardsClaim", "borrowLend", "deposit"];
  var PASSIVE_LEDGER = ["spotGenesis", "accountActivationGas", "vaultDistribution", "vaultLeaderCommission", "ledgerLiquidation", "liquidation", "deployGasAuction"];
  var SENDER_LEDGER = ["send", "spotTransfer", "internalTransfer"];

  function perpSummary(state) {
    var av = parseFloat(state.marginSummary.accountValue), lg = 0, sh = 0, n = 0;
    (state.assetPositions || []).forEach(function (ap) {
      var p = ap.position, v = parseFloat(p.positionValue), szi = parseFloat(p.szi);
      if (szi === 0) return;
      n += 1;
      if (szi > 0) lg += v; else sh += v;
    });
    return { value: av, oi: lg + sh, long: lg, short: sh, positions: n };
  }

  function ledgerEvidence(address, updates) {
    var a = address.toLowerCase(), signed = 0, passive = 0, other = {};
    updates.forEach(function (u) {
      var d = u.delta || {}, t = d.type;
      if (SIGNED_LEDGER.indexOf(t) >= 0) signed += 1;
      else if (SENDER_LEDGER.indexOf(t) >= 0) { if (String(d.user || "").toLowerCase() === a) signed += 1; else passive += 1; }
      else if (PASSIVE_LEDGER.indexOf(t) >= 0) passive += 1;
      else if (t) other[t] = 1;
    });
    return { signed: signed, passive: passive, other: Object.keys(other).sort() };
  }

  function isEoaCode(code) {
    if (code === null || code === undefined || code === "" || code === "0x" || code === "0x0") return true;
    return String(code).toLowerCase().indexOf("0xef0100") === 0;
  }

  function classify(rec) {
    var ev = [], role = rec.role, code = rec.evm_code;
    if (code !== undefined && code !== null && !isEoaCode(code))
      return { control: "contract", exposure: "not_a_key", evidence: ["contract_code"], confidence: "proven" };
    if (role === "vault" || role === "subAccount" || role === "agent")
      return { control: { vault: "vault", subAccount: "subaccount", agent: "agent" }[role], exposure: "not_a_key", evidence: ["role:" + role], confidence: "proven" };
    var agents = rec.agents || [];
    if (agents.length) ev.push("agent_approval");
    if (rec.multisig) ev.push("multisig_conversion");
    if ((rec.evm_nonce || 0) > 0) ev.push("hyperevm_tx");
    if ((rec.ledger_signed || 0) > 0) ev.push("signed_ledger_action");
    var proven = ev.length > 0, inferred = false;
    if (!proven && (rec.traded || (rec.oi || 0) > 0)) { inferred = true; ev.push("trading_history"); }
    var control;
    if (rec.multisig) control = "multisig";
    else if (agents.length) control = "key_with_agents";
    else if (rec.agents === null || rec.agents === undefined) control = "key_unchecked";
    else control = "key_direct";
    var exposure, conf;
    if (proven) { exposure = "exposed"; conf = "proven"; }
    else if (inferred) { exposure = "exposed"; conf = "inferred"; }
    else { exposure = "none_shown"; conf = "none"; }
    return { control: control, exposure: exposure, evidence: ev, confidence: conf };
  }

  var api = { perpSummary: perpSummary, ledgerEvidence: ledgerEvidence, isEoaCode: isEoaCode, classify: classify };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.QX = api;
})(typeof window !== "undefined" ? window : this);
