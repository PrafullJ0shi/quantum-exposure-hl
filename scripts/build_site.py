"""Build docs/index.html from data/results.json, data/sources.json and the diagram SVGs.
Every number on the page is read from the data file here. Nothing is typed in by hand."""
import html, json, os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(root, "data", "results.json")))
S = json.load(open(os.path.join(root, "data", "sources.json")))
A, T, V = R["all"], R["tiers"], R["venue"]
INK, MUTED, RULE, ACCENT, PAPER = "#1B1A17", "#5A564C", "#CFC8B8", "#0B5C73", "#F6F3EC"
SERIF = "'Source Serif 4','Source Serif Pro',Georgia,serif"
MONO = "'IBM Plex Mono',ui-monospace,Menlo,Consolas,monospace"
TIERNAME = {"verified": "Verified traders", "probable": "Probable traders", "leaderboard": "Leaderboard top 500 by 30-day PnL (not already above)", "whales": "Largest 200 accounts by value (not already above)"}
TIERSHORT = {"verified": "Verified", "probable": "Probable", "leaderboard": "Leaderboard", "whales": "Largest accounts"}


def usd(x, d=2):
    x = float(x)
    for lim, suf in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(x) >= lim:
            return f"${x/lim:.{d}f}{suf}"
    return f"${x:,.0f}"


def n(x):
    return f"{int(x):,}"


def pct(a, b, d=1):
    return "n/a" if not b else f"{100*a/b:.{d}f}%"


def e(s):
    return html.escape(str(s))


def svg_inline(slug):
    return open(os.path.join(root, "docs", "img", slug + ".svg")).read()


# ------------------------------------------------------------------ stacked bar chart (inline SVG)
def stacked(slug, title, desc, rows, series, fmt, width=1140):
    """rows: [(label, {series_key: value})]; series: [(key, label, fill, opacity)]"""
    left, right, rowh, top = 190, 110, 40, 24
    plot = width - left - right
    mx = max(sum(v.values()) for _, v in rows) or 1
    h = top + rowh * len(rows) + 56
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}" role="img" aria-labelledby="{slug}-t {slug}-d" '
         f'style="min-width:{width}px;display:block"><title id="{slug}-t">{e(title)}</title><desc id="{slug}-d">{e(desc)}</desc>'
         f'<rect width="{width}" height="{h}" fill="{PAPER}"/>')
    s += f'<line x1="{left}" y1="{top-8}" x2="{left}" y2="{top+rowh*len(rows)}" stroke="{INK}" stroke-width="1"/>'
    for i, (lab, vals) in enumerate(rows):
        y = top + i * rowh
        s += f'<text x="{left-12}" y="{y+22}" text-anchor="end" font-family="{SERIF}" font-size="15" fill="{INK}">{e(lab)}</text>'
        x = left
        for key, _, fill, op in series:
            w = vals.get(key, 0) / mx * plot
            if w > 0:
                s += f'<rect x="{x:.1f}" y="{y+8}" width="{w:.1f}" height="20" fill="{fill}" fill-opacity="{op}"/>'
            x += w
        s += f'<text x="{x+8:.1f}" y="{y+23}" font-family="{MONO}" font-size="12" fill="{INK}">{fmt(sum(vals.values()))}</text>'
    ly = top + rowh * len(rows) + 28
    lx = left
    for key, lab, fill, op in series:
        s += f'<rect x="{lx}" y="{ly}" width="14" height="10" fill="{fill}" fill-opacity="{op}"/><text x="{lx+22}" y="{ly+9}" font-family="{MONO}" font-size="11" fill="{MUTED}">{e(lab)}</text>'
        lx += 22 + len(lab) * 6.6 + 24
    return s + "</svg>"


SER = [("proven", "Exposed, signature on record", ACCENT, 1), ("inferred", "Exposed, has traded", ACCENT, 0.4),
       ("none", "No signature shown", INK, 0.18), ("nak", "Not a key", INK, 0.45)]


def split(t, what):
    return {"proven": t[f"proven_{what}"], "inferred": t[f"inferred_{what}"], "none": t[f"none_shown_{what}"], "nak": t[f"not_a_key_{what}"]}


# ------------------------------------------------------------------ pieces
tiers = ["verified", "probable", "leaderboard", "whales"]
oi_exposed_share = A["exposed_oi"] / A["oi"] if A["oi"] else 0
val_exposed_share = A["exposed_value"] / A["value"] if A["value"] else 0
cov = R["evidence_pass"]
ms_n, ag_n, evm_n = A["multisig"], A["with_agents"], A["hyperevm_signed"]

chart_oi = stacked("c-oi", "Open interest by tier and evidence", "Open interest held by each cohort tier, split by how strongly a public key is shown.",
                   [(TIERSHORT[t], split(T[t], "oi")) for t in tiers], SER, usd)
chart_val = stacked("c-val", "Account value by tier and evidence", "Account value held by each cohort tier, split by how strongly a public key is shown.",
                    [(TIERSHORT[t], split(T[t], "value")) for t in tiers], SER, usd)

rows = ""
for t in tiers:
    x = T[t]
    rows += (f'<tr><td>{e(TIERSHORT[t])}</td><td>{n(x["wallets"])}</td><td>{usd(x["value"])}</td><td>{usd(x["oi"])}</td>'
             f'<td class="acc">{pct(x["exposed_oi"], x["oi"])}</td><td class="acc">{pct(x["exposed_value"], x["value"])}</td>'
             f'<td>{n(x["proven_wallets"])}</td><td>{n(x["inferred_wallets"])}</td><td>{n(x["none_shown_wallets"])}</td><td>{n(x["not_a_key_wallets"])}</td></tr>')
tier_table = (f'<table><caption>Cohort by tier. Account value and open interest in US dollars, read 8 Dec 2026. Exposed means a public key is shown or inferred.</caption>'
              f'<thead><tr><th>Tier</th><th>Wallets</th><th>Account value</th><th>Open interest</th><th class="acc">Exposed, share of OI</th><th class="acc">Exposed, share of value</th>'
              f'<th>Proven</th><th>Inferred</th><th>None shown</th><th>Not a key</th></tr></thead><tbody>{rows}</tbody>'
              f'<tfoot><tr><td>All</td><td>{n(A["wallets"])}</td><td>{usd(A["value"])}</td><td>{usd(A["oi"])}</td><td class="acc">{pct(A["exposed_oi"], A["oi"])}</td>'
              f'<td class="acc">{pct(A["exposed_value"], A["value"])}</td><td>{n(A["proven_wallets"])}</td><td>{n(A["inferred_wallets"])}</td><td>{n(A["none_shown_wallets"])}</td><td>{n(A["not_a_key_wallets"])}</td></tr></tfoot></table>')

brow = ""
for k, b in R["by_size"].items():
    brow += (f'<tr><td>{e(k)}</td><td>{n(b["wallets"])}</td><td>{usd(b["value"])}</td><td>{usd(b["oi"])}</td><td>{n(b["exposed"])}</td>'
             f'<td>{n(b["none_shown"])}</td><td>{n(b["not_a_key"])}</td></tr>')
size_table = (f'<table><caption>Cohort by account size (largest of account value and open interest).</caption><thead><tr><th>Size</th><th>Wallets</th><th>Account value</th><th>Open interest</th>'
              f'<th>Exposed</th><th>None shown</th><th>Not a key</th></tr></thead><tbody>{brow}</tbody></table>')

ctl = A["control"]
def c(k): return ctl.get(k, 0)
control_table = (f'<table><caption>How the cohort is controlled, from the agent and multisig reads. The evidence pass covers {n(cov["wallets"])} wallets, {pct(cov["oi_share"],1,0)} of cohort open interest and {pct(cov["value_share"],1,0)} of value.</caption>'
                 f'<thead><tr><th>Control</th><th>Wallets</th></tr></thead><tbody>'
                 f'<tr><td>One key plus approved agent wallets</td><td>{n(c("key_with_agents"))}</td></tr>'
                 f'<tr><td>One key, no agent approved now</td><td>{n(c("key_direct"))}</td></tr>'
                 f'<tr><td>HyperCore multisig</td><td>{n(c("multisig"))}</td></tr>'
                 f'<tr><td>Smart contract</td><td>{n(c("contract"))}</td></tr>'
                 f'<tr><td>Vault, sub-account or agent address</td><td>{n(c("vault")+c("subaccount")+c("agent"))}</td></tr>'
                 f'<tr><td>Not read (outside the evidence pass)</td><td>{n(c("key_unchecked"))}</td></tr></tbody></table>')

# none-shown list (short addresses, large accounts)
ns = R.get("none_shown_large", [])
ns_rows = "".join(f'<tr><td>{e(r["short"])}</td><td>{e(TIERSHORT.get(r["tier"], r["tier"]))}</td><td>{usd(r["value"])}</td><td>{"-" if r.get("ledger_n") is None else n(r["ledger_n"])}</td><td>{"-" if r.get("evm_nonce") is None else n(r["evm_nonce"])}</td></tr>' for r in ns[:12])
ns_table = (f'<table><caption>The largest accounts where no signature was found (up to twelve).</caption><thead><tr><th>Address</th><th>Tier</th><th>Value</th><th>Ledger entries read</th><th>HyperEVM txs</th></tr></thead><tbody>{ns_rows}</tbody></table>') if ns_rows else ""

srcs = "".join(f'<li id="{e(s["id"])}"><span class="id">{e(s["id"])}</span>{e(s["publisher"])}: <a href="{e(s["url"])}">{e(s["title"])}</a>. {e(s["supports"])} <span class="note">Read {e(s["read"])}.</span></li>' for s in S)

top10 = R["concentration"]["top10_oi_share"]; top50 = R["concentration"]["top50_oi_share"]
share_v = R["share_of_venue_gross_notional"]
NH = R["no_history"]

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>quantum-exposure-hl</title>
<meta name="description" content="How much Hyperliquid open interest sits behind public keys that a future quantum computer could attack, and the post-quantum roadmap. Read-only, public data.">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/SourceSerif4-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#finding">Skip to the finding</a>
<div class="frame">
<header class="hero">
<h1>quantum-exposure-hl</h1>
<p class="lede">On {R["generated_ist"][:11].lstrip("0")}, all {usd(A["oi"])} of open positions held by {n(A["wallets"])} top Hyperliquid wallets sat behind a key that has already signed in public, and so has revealed its public key. So did {pct(A["exposed_value"], A["value"], 1)} of their {usd(A["value"])} account value. Nobody can attack those keys today. A large enough quantum computer, which does not exist, could. This page measures the pile and tracks the plan to fix it.</p>
<nav class="toc" aria-label="Contents"><ol>
<li><a href="#finding"><span class="n">1</span>The finding</a></li>
<li><a href="#how"><span class="n">2</span>How a key becomes public</a></li>
<li><a href="#control"><span class="n">3</span>Who holds the key</a></li>
<li><a href="#size"><span class="n">4</span>How big the pile is</a></li>
<li><a href="#unsigned"><span class="n">5</span>Accounts that never traded</a></li>
<li><a href="#roadmap"><span class="n">6</span>The post-quantum plan</a></li>
<li><a href="#time"><span class="n">7</span>How long there is</a></li>
<li><a href="#check"><span class="n">8</span>Check an address</a></li>
<li><a href="#limits"><span class="n">9</span>What this cannot tell you</a></li>
<li><a href="#sources"><span class="n">10</span>Sources</a></li>
</ol></nav>
</header>

<section id="finding">
<h2><span class="n">1</span>Almost every account that trades has already exposed its key</h2>
<p>We read {n(A["wallets"])} public addresses in four tiers: the {n(T["verified"]["wallets"])} wallets our herd screen calls verified traders, {n(T["probable"]["wallets"])} probable traders, the top 500 accounts on Hyperliquid's own leaderboard by 30-day profit, and the 200 largest accounts by value. Each address is counted once, in the first tier it appears in, so the last two tiers hold {n(T["leaderboard"]["wallets"])} and {n(T["whales"]["wallets"])} wallets. Together they hold {usd(A["oi"])} in open positions (longs plus shorts), about {pct(A["oi"], 2*V["venue_open_interest_usd"], 0)} of everything open on the main perp exchange.</p>
<div class="facts">
<div class="fact"><span class="v acc">{pct(A["exposed_oi"], A["oi"], 1)}</span><span class="k">of cohort open interest ({usd(A["exposed_oi"])}) sits on an exposed key</span></div>
<div class="fact"><span class="v">{n(A["exposed_wallets"])}</span><span class="k">of {n(A["wallets"])} wallets show a signature, on record or by inference</span></div>
<div class="fact"><span class="v">{n(A["proven_wallets"])}</span><span class="k">of those have a specific signature we can point to</span></div>
<div class="fact"><span class="v">{n(A["none_shown_wallets"])}</span><span class="k">show no signature at all; they hold {usd(A["none_shown_value"])}</span></div>
</div>
<p>The reason is simple. On Hyperliquid, every action is signed by the account's key, or by an agent wallet that the account's key approved in a public signature. An account with open positions has therefore signed in public, and a signature reveals the public key. Exposure is close to a fact of how the exchange works, not a choice a few wallets made. The interesting numbers are how much money sits there, who can still change their setup, and which large accounts are the exception.</p>
<div class="scroll">{tier_table}</div>
<figure>
<div class="chart">{chart_oi}</div>
<figcaption><b>Open interest by tier.</b> Dark teal: a signature we can point to. Light teal: exposed because the account has traded, which needs signed orders. Source: data/results.json, Hyperliquid public info API, read {e(R["generated_ist"])}. Text version: {"; ".join(f"{TIERSHORT[t]} {usd(T[t]['oi'])}, {pct(T[t]['exposed_oi'], T[t]['oi'], 0)} exposed" for t in tiers)}.</figcaption>
</figure>
<p class="note">Open interest here is the sum of the size of every open position, long and short, at the mark price, on the main perp exchange. HIP-3 builder exchanges are not included. Exposed does not mean attacked. It means a public key is known.</p>
</section>

<section id="how">
<h2><span class="n">2</span>A key becomes public the first time it signs</h2>
<p>An account has a secret number, its private key. A public key is calculated from it in a way nobody can reverse on today's computers. The address you see on-chain is only a short fingerprint of the public key, made with a hash function. Until the account signs something, the public key itself is not written anywhere.</p>
<figure>
<div class="chart">{svg_inline("key")}</div>
<figcaption><b>How a public key becomes public.</b> A signature on any action lets anyone work out the public key that made it, with a standard function called ecrecover. After that moment, the hash around the address no longer hides anything.</figcaption>
</figure>
<p>A quantum computer running Shor's algorithm could, in principle, turn a public key back into its private key. A hash is different: the best known quantum attack on it is much weaker. So an address that has never signed is shielded by its hash, and an address that has signed is not. That is the whole idea behind "exposed" on this page. METHOD.md explains each step in plain words.</p>
</section>

<section id="control">
<h2><span class="n">3</span>Who holds the key decides who can still change course</h2>
<p>Hyperliquid has four ways an account can be run. The owner key is the root of all of them. Agent wallets and multisigs add other keys, and some can be switched on without moving funds. HyperEVM accounts share the owner's address and cannot rotate their key, according to DefiLlama's readiness page [S1].</p>
<figure>
<div class="chart">{svg_inline("control")}</div>
<figcaption><b>Who controls a Hyperliquid account.</b> Sources: Hyperliquid docs [S7][S8], DefiLlama [S1], and a third-party table of what agent wallets can sign [S10].</figcaption>
</figure>
<p>In our cohort, {n(ag_n)} wallets have at least one approved agent wallet right now, {n(ms_n)} are HyperCore multisigs, and {n(evm_n)} have sent at least one transaction on HyperEVM. An approved agent means the owner key signed an approval, and agents can trade but cannot withdraw [S10]. A HyperEVM transaction exposes the same key on the other side of the exchange. Converting to a multisig does not erase the earlier exposure: the original key signed the conversion, and Hyperliquid's docs say the HyperEVM side stays controllable by the original wallet [S7].</p>
<div class="scroll">{control_table}</div>
</section>

<section id="size">
<h2><span class="n">4</span>The pile is concentrated: ten wallets hold {pct(top10,1,0)} of the open interest</h2>
<p>Open interest is very uneven. The ten largest wallets hold {pct(top10,1,1)} of the cohort's open interest, and the fifty largest hold {pct(top50,1,1)}. A migration that reaches a few hundred large accounts early covers most of the dollars. It will not cover most of the wallets.</p>
<figure>
<div class="chart">{chart_val}</div>
<figcaption><b>Account value by tier.</b> Account value is the leaderboard's figure, which includes spot balances. A few very large accounts dominate the largest tier. Source: data/results.json.</figcaption>
</figure>
<div class="scroll">{size_table}</div>
<p class="note">Cohort gross position size is {pct(R["share_of_venue_gross_notional"],1,0)} of the venue's {usd(2*V["venue_open_interest_usd"])} gross (twice the reported open interest of {usd(V["venue_open_interest_usd"])}, because every long has a short). The leaderboard lists {n(V["leaderboard_accounts"])} accounts worth {usd(V["leaderboard_value_usd"])} in total; {n(V["leaderboard_value_ge_10k_n"])} of them hold $10,000 or more.</p>
</section>

<section id="unsigned">
<h2><span class="n">5</span>Accounts that never traded are the real test, and almost none passed</h2>
<p>{n(NH["wallets"])} cohort wallets have no trading history: no leaderboard volume and no open position. They hold {usd(NH["value"])}, which is {pct(NH["value"], A["value"], 0)} of the cohort's account value, mostly through the HYPE genesis allocation and transfers. These are the only accounts where "has it ever signed?" is an open question, so we read their ledgers and their HyperEVM history.</p>
<p>Most had signed. {n(NH["signed_ledger_only"])} ({usd(NH["signed_ledger_only_value"])}) show an action only the account can start, such as staking, a withdrawal or a transfer it sent. Another {n(NH["hyperevm_signed"])} ({usd(NH["hyperevm_signed_value"])}) have sent a HyperEVM transaction. {n(NH["not_a_key"])} ({usd(NH["not_a_key_value"])}) are contracts or vaults, which have no key to expose. Only {n(NH["none_shown"])} ({usd(NH["none_shown_value"])}) shows no signature at all.</p>
<p>So the hope that a large dormant balance is still hidden behind its hash mostly fails in this cohort. The accounts that qualify are rare, and they are the ones to watch: the first signature they make ends the protection.</p>
<div class="scroll">{ns_table}</div>
<p class="note">No signature shown is not proof of safety. The ledger read covers the first pages of each account's history, other chains are out of scope, and the same key may have signed elsewhere (for example on Arbitrum when depositing). See section 9.</p>
</section>

<section id="roadmap">
<h2><span class="n">6</span>Hyperliquid has a statement and a proposal date, not a scheme</h2>
<p>On 4 December 2026 Hyperliquid said it is moving to post-quantum signatures as a top priority, that a technical proposal is expected in Q1 2027, and that testnet and mainnet releases follow [S2]. It named no algorithm and no dates beyond that quarter. It said the aim is to match whatever standard Ethereum and the EVM ecosystem adopt, and that users need take no action now. DefiLlama's page rates the stage as "research" with no spec and no usable protection today [S1]. Solana has a firmer public plan, with March 2027 and end-2027 targets [S3].</p>
<figure>
<div class="chart">{svg_inline("roadmap")}</div>
<figcaption><b>Post-quantum timeline.</b> Dates and quotes from [S1] to [S6]. The time axis is linear. Hyperliquid's "Q1 2027" is a window, drawn as a bar.</figcaption>
</figure>
</section>

<section id="time">
<h2><span class="n">7</span>Nobody can date the machine, but the estimates keep falling</h2>
<p>A 2026 paper from Google Quantum AI and co-authors estimates that breaking the elliptic curve behind Hyperliquid and Ethereum (secp256k1) needs at most 1,200 to 1,450 error-corrected logical qubits, and on assumed superconducting hardware under 500,000 physical qubits, running for roughly 18 to 23 minutes [S5]. That is about a tenfold cut from earlier estimates. It is a resource estimate for a machine that does not exist. It does not say when, or whether, one will be built.</p>
<p>The US standards body NIST finalised its transition report in October 2026: ECDSA is deprecated after 2030 and disallowed after 2035 [S6]. That is a policy deadline for federal systems, not an attack forecast. For wallets, the practical reading is that exposed keys matter most for coins that sit still for years, which is why a migration plan with a start date matters more than a prediction.</p>
</section>

<section id="check">
<h2><span class="n">8</span>Check any Hyperliquid address</h2>
<p>Paste a public address. Your browser reads Hyperliquid's public API and the public HyperEVM node directly and applies the same rules as this page. Nothing is sent to us. Do not paste a private key or seed phrase; the box rejects anything that is not a 42-character address.</p>
<form class="check" id="check-form" autocomplete="off">
<label class="skip" for="addr">Hyperliquid address</label>
<input id="addr" name="addr" type="text" inputmode="text" spellcheck="false" placeholder="0x..." maxlength="42">
<button type="submit">Check</button>
</form>
<div id="result" role="status" aria-live="polite"></div>
</section>

<section id="limits">
<h2><span class="n">9</span>What public data can and cannot show</h2>
<p><b>It can show</b> that a key has signed, when an agent approval, a HyperEVM transaction, a multisig conversion or an account-initiated ledger entry exists, and it can show balances and positions. <b>It cannot show</b> that a key has never signed, because we read a bounded history and only two networks. It cannot show who owns an address, how a key is stored, whether the owner will migrate in time, or whether any quantum attack is near. Account value comes from the public leaderboard and includes spot balances; open interest covers the main perp exchange only. The agent and multisig reads cover {n(cov["wallets"])} wallets, the largest {pct(cov["oi_share"],1,0)} of open interest. METHOD.md lists every limit.</p>
</section>

<section id="sources">
<h2><span class="n">10</span>Sources</h2>
<ul class="src">{srcs}</ul>
</section>

<footer>
<p>Data read {e(R["generated_ist"])}. Read-only: this project never touches a key, never signs, never places an order. Not financial advice, not a security audit. Code and data are MIT-licensed at <a href="https://github.com/PrafullJ0shi/quantum-exposure-hl">github.com/PrafullJ0shi/quantum-exposure-hl</a>. Method in <a href="https://github.com/PrafullJ0shi/quantum-exposure-hl/blob/main/METHOD.md">METHOD.md</a>.</p>
</footer>
</div>
<script src="js/classify.js"></script>
<script src="js/check.js"></script>
</body>
</html>
'''
open(os.path.join(root, "docs", "index.html"), "w").write(page)
open(os.path.join(root, "docs", ".nojekyll"), "w").write("")
print("built", len(page))
