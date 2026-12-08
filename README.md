<p align="center"><img src="docs/img/banner.svg" alt="quantum-exposure-hl" width="100%"></p>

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

Read 08 Dec 2026, 18:51 IST. Cohort: 2,498 public addresses, counted once each in the first tier they fit. Exposed means a public key is shown (a signature on record) or implied (the account has traded, which needs signed orders).

| Tier | Wallets | Account value | Open interest | Exposed, share of OI | Exposed, share of value | No signature shown |
|---|---|---|---|---|---|---|
| Verified traders | 807 | $145.69M | $68.62M | 100.0% | 98.8% | 0 |
| Probable traders | 1,104 | $330.91M | $172.43M | 92.1% | 99.6% | 0 |
| Leaderboard top 500 (30-day PnL) | 443 | $2.85B | $1.86B | 99.2% | 94.6% | 1 |
| Largest 200 accounts | 144 | $24.29B | $326.56M | 100.0% | 96.8% | 0 |
| **All** | **2,498** | **$27.62B** | **$2.43B** | **98.8%** | **96.6%** | **1** |

- 98.8% of the cohort's $2.43B open interest ($2.40B) is on keys that have signed. The cohort is about 21% of the venue's gross positions ($11.66B, twice the reported open interest of $5.83B).
- 98 wallets never traded and hold $23.15B (84% of cohort value). 88 of them have signed anyway (staking, withdrawals, transfers, HyperEVM), 9 are contracts or vaults, and 1 ($4.65M) shows no signature.
- The ten largest wallets hold 33% of the cohort's open interest.
- 430 wallets have approved agent wallets now, 20 are HyperCore multisigs, 766 have sent a HyperEVM transaction. These reads cover the largest 1,035 wallets, 99% of the open interest.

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
