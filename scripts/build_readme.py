"""Write README.md and the numbers in HACKATHON.md from data/results.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(root, "data", "results.json")))
A, T, V = R["all"], R["tiers"], R["venue"]
cov = R["evidence_pass"]
NH = R["no_history"]


def usd(x, d=2):
    x = float(x)
    for lim, suf in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(x) >= lim:
            return f"${x/lim:.{d}f}{suf}"
    return f"${x:,.0f}"


def pct(a, b, d=1):
    return "n/a" if not b else f"{100*a/b:.{d}f}%"


def n(x):
    return f"{int(x):,}"

tiers = [("verified", "Verified traders"), ("probable", "Probable traders"), ("leaderboard", "Leaderboard top 500 (30-day PnL)"), ("whales", "Largest 200 accounts")]
rows = "\n".join(f"| {lab} | {n(T[k]['wallets'])} | {usd(T[k]['value'])} | {usd(T[k]['oi'])} | {pct(T[k]['exposed_oi'], T[k]['oi'])} | {pct(T[k]['exposed_value'], T[k]['value'])} | {n(T[k]['none_shown_wallets'])} |" for k, lab in tiers)
rows += f"\n| **All** | **{n(A['wallets'])}** | **{usd(A['value'])}** | **{usd(A['oi'])}** | **{pct(A['exposed_oi'], A['oi'])}** | **{pct(A['exposed_value'], A['value'])}** | **{n(A['none_shown_wallets'])}** |"
date = R["generated_ist"]

readme = f'''<p align="center"><img src="docs/img/banner.svg" alt="quantum-exposure-hl" width="100%"></p>

<p align="center">
  <a href="https://prafullj0shi.github.io/quantum-exposure-hl/"><img alt="Live site" src="https://img.shields.io/badge/site-live-0B5C73?style=flat-square"></a>
  <img alt="Read-only" src="https://img.shields.io/badge/access-read--only-1B1A17?style=flat-square">
  <img alt="Data" src="https://img.shields.io/badge/data-public%20only-5A564C?style=flat-square">
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-5A564C?style=flat-square"></a>
  <img alt="Not advice" src="https://img.shields.io/badge/not-financial%20advice-5A564C?style=flat-square">
</p>

A wallet that has signed a transaction has shown its public key to everyone. A large enough quantum computer, which does not exist today, could use that key to work out the private key. This project reads public Hyperliquid data to measure how much open interest and account value sits behind keys that have already signed, and tracks the post-quantum plan.

It is read-only. It holds no keys, signs nothing and never calls the trading endpoint. The method is written in plain words in [METHOD.md](METHOD.md), and every number comes from a file you can check.

**Live site:** https://prafullj0shi.github.io/quantum-exposure-hl/ (includes a box that checks any single address in your browser)

## Result

Read {date}. Cohort: {n(A["wallets"])} public addresses, counted once each in the first tier they fit. Exposed means a public key is shown (a signature on record) or implied (the account has traded, which needs signed orders).

| Tier | Wallets | Account value | Open interest | Exposed, share of OI | Exposed, share of value | No signature shown |
|---|---|---|---|---|---|---|
{rows}

- {pct(A["exposed_oi"], A["oi"], 1)} of the cohort's {usd(A["oi"])} open interest ({usd(A["exposed_oi"])}) is on keys that have signed. The cohort is about {pct(A["oi"], 2*V["venue_open_interest_usd"], 0)} of the venue's gross positions ({usd(2*V["venue_open_interest_usd"])}, twice the reported open interest of {usd(V["venue_open_interest_usd"])}).
- {n(NH["wallets"])} wallets never traded and hold {usd(NH["value"])} ({pct(NH["value"], A["value"], 0)} of cohort value). {n(NH["signed_ledger_only"]+NH["hyperevm_signed"])} of them have signed anyway (staking, withdrawals, transfers, HyperEVM), {n(NH["not_a_key"])} are contracts or vaults, and {n(NH["none_shown"])} ({usd(NH["none_shown_value"])}) shows no signature.
- The ten largest wallets hold {pct(R["concentration"]["top10_oi_share"], 1, 0)} of the cohort's open interest.
- {n(A["with_agents"])} wallets have approved agent wallets now, {n(A["multisig"])} are HyperCore multisigs, {n(A["hyperevm_signed"])} have sent a HyperEVM transaction. These reads cover the largest {n(cov["wallets"])} wallets, {pct(cov["oi_share"], 1, 0)} of the open interest.

Hyperliquid said on 4 Dec 2026 that post-quantum signatures are a top priority and that a technical proposal is expected in Q1 2027, with no scheme and no later dates. Solana targets 31 Mar 2027 for asset security. Sources and dates are in [data/sources.json](data/sources.json).

## Run it

Python 3.10 or newer, standard library only. No keys, no sign-in.

```
python3 -m qexp.cli 0xAnyPublicAddress       # one address, read-only
.venv/bin/python -m pytest -q tests          # classification rules
node tests/parity.test.js                    # the browser copy of the rules
```

To reproduce the full run, build a cohort file (`address,tier`) and run the passes in order: `scripts/pass1_state.py`, `eligible.py`, `pass2_evidence.py`, `pass3_evm.py`, `pass4_ledger.py`, then `aggregate.py` and `build_site.py`. The scripts pace themselves under Hyperliquid's published request weights, and every pass can be stopped and resumed.

## What is here

| Path | What |
|---|---|
| `METHOD.md` | the cryptography in simple words, the data, every step and why, the limits |
| `DESIGN.md` | the design spec the site and diagrams follow |
| `HACKATHON.md` | checklist and draft post for the Quantum Solana hackathon |
| `qexp/` | API client, classification rules, command-line check |
| `scripts/` | cohort export, scan passes, aggregation, site and diagram builders |
| `data/` | `results.json` (all numbers), `wallets.csv` (shortened addresses), `sources.json` |
| `docs/` | the GitHub Pages site |

## Limits

Public data shows that a key has signed. It cannot show that a key has never signed, who owns an address, or when a quantum computer will exist. Exposed is not attacked. Value is not risk. Open interest covers the main perp exchange only. The full list is in [METHOD.md](METHOD.md#7-what-public-data-can-and-cannot-show).

## Related work

Two Solana scanners exist: [KEYWARD](https://github.com/LightxSolami/KEYWARD) and [QSHIFT](https://github.com/DosukaSOL/qshift). Both read Solana addresses. This project is the Hyperliquid case: it measures a venue's open interest and top-trader wallets rather than one address at a time, and it separates HyperCore from HyperEVM exposure.

MIT licence. Not financial advice.
'''
open(os.path.join(root, "README.md"), "w").write(readme)
print("readme", len(readme))

# ---------------------------------------------------------------- HACKATHON.md
repo = "https://github.com/PrafullJ0shi/quantum-exposure-hl"
site = "https://prafullj0shi.github.io/quantum-exposure-hl/"
post_a = (f"Every Hyperliquid trader who has signed an order has already shown their public key. "
          f"I measured it: {pct(A['exposed_oi'], A['oi'], 0)} of the {usd(A['oi'], 1)} open across {n(A['wallets'])} top wallets sits behind a key that has signed. "
          f"Read-only, public data, with the post-quantum timeline.\n\n{site}")
hack = f'''# Quantum Solana: entry checklist

Nothing here has been posted or submitted. Everything marked draft is for the owner to review and send.

Hackathon page, read 8 Dec 2026: https://hackathons.solana.com/hackathons/quantum-solana

## Facts from the hackathon page

| Item | What the page says | In IST |
|---|---|---|
| Launch | Dec 9, 2026 ("in 1 day" when read) | time of day not shown |
| Submissions close | Wednesday 16 December, 4:00pm ET | Thursday 17 Dec 2026, 02:30 IST (4:00pm EST is 21:00 UTC) |
| Judging | through 23 December | |
| Prize pool | shown as $0 when read; sponsor bounties are judged and paid by each sponsor | |
| Registered | 34, with 0 submissions when read | |

Check the close time in the registration form before relying on it. An earlier brief for this project said 17 Dec 07:30 IST, which does not match 4:00pm ET.

## Rules that decide whether an entry counts

- Register, then **Submit Project** before the deadline. Edits are allowed until it closes.
- Include at least one link: GitHub, live demo or video.
- **Post the project on X and put the post's link in the project description. Entries without one are not eligible.**
- One submission per team. Invite teammates from the submit form.
- **Judges score what was built during the hackathon.** "Building on an existing project? Say in your description what you added during the hackathon." Open-source components are fine if you say so.

## The date problem, and what to do about it

The Hyperliquid scanner in this repository was built on 8 Dec 2026, **before** the hackathon launches on 9 Dec. Its commit dates show that. If it is submitted as is, a judge can fairly say it was not built during the hackathon. Plan around that:

1. State openly in the description that the Hyperliquid scanner, method and site are an existing open-source project (commit history in the repo), and list exactly what was added during the hackathon.
2. Build the Solana module and the cross-chain comparison below **after launch**, in commits dated 9 to 16 Dec, so the new work is visible in the history. Submit those as the hackathon entry, with the Hyperliquid core as the foundation it extends.
3. Do not backdate, squash or rewrite history.

## What judges ask

One question: would this help Solana get ready for quantum computers? They look for a real problem, a working end-to-end demo, sound cryptography, and quality of execution. The page lists "Readiness: scanners and dashboards that show where apps, programs and infrastructure rely on cryptography that will need replacing" as an invited category.

## What exists already, and what is new here

| Tool | What it does | Hyperliquid? |
|---|---|---|
| KEYWARD ([source](https://github.com/LightxSolami/KEYWARD)) | Static client-side Solana scanner for public addresses, ranks wallets by SOL balance, includes an ML-DSA-44 demo | No |
| QSHIFT ([source](https://github.com/DosukaSOL/qshift)) | Read-only Solana scanner: authorities behind an address, evidence manifests, migration planner | No |
| This project | Measures how much **Hyperliquid** open interest and top-trader account value sits on already-exposed keys, separates HyperCore from HyperEVM, agent wallets and multisigs, tracks Hyperliquid's roadmap, and checks any single Hyperliquid address in the browser | Yes |

New here: the Hyperliquid angle, the cohort-level dollar measurement, and the classification of agent, multisig, contract and vault control. Say plainly in the entry that Solana scanners exist and that this is not another one.

## Proposed hackathon work (to be built after launch)

A Solana module, so the entry answers the judges' question for Solana and not only for Hyperliquid:

- [ ] Solana address reader (read-only RPC): is the address on the Ed25519 curve (a key wallet) or off it (a program-derived address with no key); owner program; signature count and first and last signature time.
- [ ] Say the key difference in the output: a Solana address **is** the public key, so a wallet is exposed from the day it is created, with no hash in front of it. On Hyperliquid and Ethereum an address is a hash and a key is exposed only after its first signature. Solana's plan ([post](https://solana.com/news/solana-is-going-post-quantum)) answers that with pre-registered recovery keys (target Q1 2027) and a proof of key ownership that works even after a curve break (Ed25519-PoKoS).
- [ ] Control classification on Solana: key wallet, program-derived, multisig (for example Squads), stake authority, program upgrade authority.
- [ ] Side-by-side page: for the same top-trader style cohort, how much value is on exposed keys on Hyperliquid and what each chain's migration path is.
- [ ] Tests, a live demo link, and a 90-second screen recording.
- [ ] README section "Built during the hackathon" listing each commit.

## Submission checklist

- [ ] Registered on the hackathon site.
- [ ] Solana module built and tested (commits dated 9 to 16 Dec).
- [ ] Repo public: {repo}
- [ ] Live demo: {site}
- [ ] Optional 90-second video link.
- [ ] X post published, link copied into the description.
- [ ] Description says what is existing and what was added during the hackathon.
- [ ] Numbers on the site re-read on the day (`scripts/` passes, then `build_site.py`).
- [ ] Submitted before Thu 17 Dec 02:30 IST (confirm in the form).

## Draft X post (not posted)

{post_a}

Characters: about {len(post_a) - len(site) + 23}, with the link counted as 23. Add the hackathon account tag and the repo link in a reply, and update the numbers if the data is re-read. If the Solana module is built, add one line saying so before posting; do not claim it earlier.

## Draft project description (not submitted)

> quantum-exposure-hl measures how much Hyperliquid open interest and account value sits behind public keys that have already signed in public, which is the precondition for a future quantum attack, and tracks the post-quantum roadmap. It reads public data only, holds no keys, and explains the method in plain words (METHOD.md). Existing before the hackathon: the Hyperliquid scanner, method and site (commit history in the repo, 8 Dec 2026). Added during the hackathon: [list the Solana module and comparison commits here]. Open-source components: none beyond the standard library; fonts are SIL OFL. X post: [link]. Not financial advice, not an audit.
'''
open(os.path.join(root, "HACKATHON.md"), "w").write(hack)
print("hackathon", len(hack), "post chars", len(post_a) - len(site) + 23)
