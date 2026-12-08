/* Read-only address checker. It sends the address you type to Hyperliquid's public info API and to the
   public HyperEVM JSON-RPC, and nothing else. It never asks for, receives or stores a key. */
(function () {
  var INFO = "https://api.hyperliquid.xyz/info", EVM = "https://rpc.hyperliquid.xyz/evm";
  var form = document.getElementById("check-form"), input = document.getElementById("addr"), btn = form.querySelector("button");
  var out = document.getElementById("result");

  function post(url, body) {
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status); return r.json();
    });
  }
  function info(type, extra) { return post(INFO, Object.assign({ type: type }, extra)); }
  function usd(n) { return "$" + Math.round(n).toLocaleString("en-US"); }
  function el(tag, text, cls) { var e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; }

  var WORDS = {
    agent_approval: "an approved agent wallet exists, so the owner key signed an approval",
    multisig_conversion: "the account was converted to a multisig, which the original key signed",
    hyperevm_tx: "the address has sent transactions on HyperEVM",
    signed_ledger_action: "the ledger shows actions only this account can start",
    trading_history: "the account has traded or holds positions, which needs signed orders",
    contract_code: "the address is a smart contract",
  };
  var HEAD = {
    "exposed:proven": "Exposed. A signature by this account's key is on record.",
    "exposed:inferred": "Exposed, by inference. It has traded, which cannot happen without signing.",
    "none_shown:none": "No signature shown. Nothing we can read says this key has signed.",
    "not_a_key:proven": "Not a key. This address is controlled by something else.",
  };

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var a = input.value.trim().toLowerCase();
    out.className = "on"; out.replaceChildren();
    if (!/^0x[0-9a-f]{40}$/.test(a)) { out.appendChild(el("p", "That is not a 42-character 0x address. Paste a public address only, never a private key or seed phrase.")); return; }
    btn.disabled = true; out.appendChild(el("p", "Reading public data..."));
    var evmReq = post(EVM, [
      { jsonrpc: "2.0", id: 1, method: "eth_getTransactionCount", params: [a, "latest"] },
      { jsonrpc: "2.0", id: 2, method: "eth_getCode", params: [a, "latest"] }]);
    Promise.all([
      info("clearinghouseState", { user: a }), info("extraAgents", { user: a }), info("userToMultiSigSigners", { user: a }),
      info("userRateLimit", { user: a }), info("userNonFundingLedgerUpdates", { user: a, startTime: 0 }), info("userRole", { user: a }), evmReq, info("userFills", { user: a }),
    ]).then(function (r) {
      var st = QX.perpSummary(r[0]), agents = r[1] || [], ms = r[2], rl = r[3], led = QX.ledgerEvidence(a, r[4] || []), role = (r[5] || {}).role;
      var evm = {}; r[6].forEach(function (o) { evm[o.id] = o.result; });
      var nonce = parseInt(evm[1], 16) || 0, code = evm[2];
      var fills = r[7] || [], traded = parseFloat(rl.cumVlm) > 0 || st.positions > 0 || fills.length > 0;
      var c = QX.classify({ role: role, agents: agents, multisig: ms, evm_nonce: nonce, evm_code: code, ledger_signed: led.signed, traded: traded, oi: st.oi });
      out.replaceChildren();
      out.appendChild(el("h3", HEAD[c.exposure + ":" + c.confidence] || c.exposure));
      var dl = el("dl");
      function row(k, v) { dl.appendChild(el("dt", k)); dl.appendChild(el("dd", v)); }
      row("Control", { key_direct: "one key, no agents approved now", key_with_agents: "owner key plus " + agents.length + " approved agent wallet(s)", multisig: "HyperCore multisig", contract: "smart contract", vault: "vault", subaccount: "sub-account", agent: "agent wallet" }[c.control] || c.control);
      row("Evidence", c.evidence.length ? c.evidence.map(function (e) { return WORDS[e] || e; }).join("; ") : "none found");
      row("Perp account value", usd(st.value) + " (main perp dex only)");
      row("Open interest", usd(st.oi) + " across " + st.positions + " position(s)");
      row("All-time volume", usd(parseFloat(rl.cumVlm)));
      row("Recent fills read", String(fills.length) + " (spot and perp, most recent 2,000 at most)");
      row("HyperEVM transactions", String(nonce));
      row("Signed ledger actions", String(led.signed) + (led.other.length ? " (unclassified types: " + led.other.join(", ") + ")" : ""));
      row("Role", role || "unknown");
      out.appendChild(dl);
      out.appendChild(el("p", "Public data read at " + new Date().toISOString().slice(0, 19) + "Z. Not an audit, not financial advice. See the limits section.", "note"));
    }).catch(function (e) {
      out.replaceChildren(); out.appendChild(el("p", "Could not read the public API (" + e.message + "). The rate limit may be busy; try again in a minute."));
    }).finally(function () { btn.disabled = false; });
  });
})();
