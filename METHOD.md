# Method

This file explains every step of the project and why it is done that way, in plain words. Numbers are not typed here. They live in [`data/results.json`](data/results.json) and on the [site](https://prafullj0shi.github.io/quantum-exposure-hl/), both produced by the code in this repository.

Not financial advice. Not a security audit. Read-only: nothing in this repository holds a key, signs anything, or places an order.

## 1. The question

If a large quantum computer is ever built, which Hyperliquid accounts could it attack, and how much money is behind them? The answer depends on one thing about each account: **has its public key already been revealed?** Section 2 explains why. Sections 3 to 6 explain how we find out from public data. Section 7 says what we cannot know.

## 2. The cryptography you need, in simple words

**Private key.** A secret 256-bit number. Whoever has it controls the account. It is never published.

**Public key.** A point on a mathematical curve, calculated from the private key. Hyperliquid, Ethereum and Bitcoin all use the same curve, called secp256k1. Going from private key to public key is easy. Going back is believed to be impossible on every computer that exists today.

**Address.** Not the public key. An Ethereum-style address (which Hyperliquid uses) is the last 20 bytes of a hash of the public key, made with Keccak-256. A hash is a one-way fingerprint. From an address alone you cannot get the public key. This is why an account that has only received funds, and never signed anything, keeps its public key hidden.

**Signature.** To do anything (place an order, withdraw, approve an agent) the owner signs a message with the private key. The scheme is ECDSA. A property of ECDSA is that anyone holding the message and the signature can calculate the public key that made it. The function is called `ecrecover`, and every Ethereum tool has it. So the moment an account signs something that appears publicly, its public key is public.

**What a quantum computer would change.** Shor's algorithm, run on a large enough fault-tolerant quantum computer, can turn a public key back into the private key. It would break ECDSA on secp256k1. It does not break hash functions in the same way: the best known quantum attack on a hash, Grover's algorithm, only gives a square-root speed-up, which is not enough to matter for Keccak-256. So:

- an address that has **never signed** is protected by its hash;
- an address that **has signed** has a public key anyone can read, and that key is what Shor's algorithm would attack.

![How a public key becomes public](docs/img/key.svg)

**Two kinds of attack, only one measured here.** The first is an attack on a key that is already public and sits still while the attacker works. This is what "exposed" measures. The second is an attack on a transaction in flight: a key becomes public when you sign, and an attacker with a very fast quantum computer might try to steal the funds before the transaction is confirmed. Google's 2026 estimate [S5] says the first fast machines could in principle attempt that for chains with slow confirmation. We have not assessed Hyperliquid's confirmation time against it. We only measure the first kind.

**Exposed is not attacked.** No machine that can do this exists. Exposed means a public key is known, which is the precondition for the attack. It is not a vulnerability that anyone can use today.

## 3. How Hyperliquid works, for this question

- **HyperCore** is the exchange. Every action is signed with an Ethereum-style key, either as a direct EIP-712 message (transfers, withdrawals, approvals) or as an "L1 action" signed through a wrapper called a phantom agent [S1]. Either way the signature lets anyone recover the public key.
- **Agent (API) wallets.** An account can approve other keys to trade for it. The owner key signs the approval, which is public. An agent can place and cancel orders. It cannot withdraw or send money to another address [S8][S10].
- **Multisig.** An account can be converted to a multisig with `ConvertToMultiSigUser`. After that, actions need signatures from the authorised keys [S7]. The original key signed the conversion, so it was already exposed. The HyperEVM side of the address stays controllable by the original wallet [S7].
- **Sub-accounts and vaults** have no key of their own. The master key or vault leader controls them.
- **HyperEVM** is an Ethereum-compatible chain on the same address. Its transactions are ordinary Ethereum transactions, so any transaction exposes the key. DefiLlama notes HyperEVM accounts cannot change keys [S1].
- **Smart contracts** have addresses but no private key. Code decides what they do, and a contract can act on HyperCore through a precompile called CoreWriter. A contract address is therefore "not a key" for this project.

![Who controls a Hyperliquid account](docs/img/control.svg)

### The key argument

> Every action on HyperCore is authorised by the account's own key, or by an agent that the account's own key approved in a public signature, or (for multisigs) by keys that the account's own key authorised. Therefore any account that has ever acted has, at some point, exposed its owner key.

This is why almost every trading account is exposed. We say it plainly rather than hide it behind a percentage. The measurable things are where the money sits, which accounts are exceptions, and what each account could do to change its setup.

## 4. The data

All of it is public and read-only.

| Source | What we read | Why |
|---|---|---|
| Hyperliquid info API, `clearinghouseState` | account value and every open position | open interest and size of each wallet |
| `extraAgents` | approved agent wallets now | proves the owner key signed an approval; shows how the wallet is run |
| `userToMultiSigSigners` | multisig configuration, or none | tells us whether it is a HyperCore multisig |
| `userRole` (largest accounts only) | user, vault, sub-account, agent | to avoid calling a vault's address a key |
| `userNonFundingLedgerUpdates` (accounts with no trading history only) | transfers, withdrawals, staking, deposits | finds out whether a non-trading account has ever signed |
| `userFills` (accounts still showing no signature) | any fill, spot included | the leaderboard's volume is perp only, so this catches spot-only traders |
| HyperEVM JSON-RPC `eth_getTransactionCount`, `eth_getCode` | number of transactions sent, and whether the address is a contract | a transaction proves the key signed; code means a contract |
| Hyperliquid public leaderboard file | account value and volume for 47,606 accounts | the leaderboard tiers, the account-value figure, all-time volume as trading evidence |
| `metaAndAssetCtxs` | open interest per asset | venue-wide context |

Request weights follow Hyperliquid's published limits [S9]. The scanner paces itself under a weight budget, retries politely, and never calls the exchange (trading) endpoint.

## 5. The cohort and tiers

An address is counted once, in the first tier it fits.

1. **Verified**: wallets that pass every strict check of the [herd of top traders](https://github.com/PrafullJ0shi/herd-of-top-traders) screen (not a market maker, not a hedger, not a one-hit wallet, and so on).
2. **Probable**: wallets that pass a scored version of the same checks.
3. **Leaderboard**: the top 500 accounts by 30-day profit on Hyperliquid's own leaderboard that are not already above.
4. **Largest accounts**: the 200 accounts with the most account value on the leaderboard that are not already above.

The cohort file used for the published run is not committed, because the herd screen's database is not part of this repository. [`scripts/export_herd_cohort.py`](scripts/export_herd_cohort.py) shows exactly how it was built, and the scanner takes any list of addresses. A short exclusion list can drop addresses on request.

## 6. The steps, and why

1. **Read each wallet's positions** (`clearinghouseState`). Why: open interest is the sum of the size of every open position at the mark price, long and short. Account value is taken from the leaderboard when the wallet is on it, because that figure includes spot balances and unified accounts, otherwise from the perp account.
2. **Choose who gets the heavier reads.** Wallets with at least $10,000 of value or any open interest. Why: Hyperliquid limits requests per IP address, and wallets below that line hold a negligible share of dollars.
3. **Read agents and multisig** (`extraAgents`, `userToMultiSigSigners`), largest wallets first. Why: an approved agent is a specific, checkable trace of the owner key signing; a multisig changes who can act. Because of the request limit, this pass covers the largest wallets first and the site states exactly how much of the open interest and value it covers.
4. **Read the HyperEVM nonce and code.** The nonce counts transactions the address has sent on HyperEVM. Above zero means the key signed there. Code that is not empty (and not an EIP-7702 delegation, which starts `0xef0100` and still has a key) means a contract.
5. **Read the ledger of accounts with no trading history.** For wallets with no volume on the leaderboard and no open positions, we read the account's non-funding ledger and count entries that only the account itself can start (a withdrawal, a transfer it sends, a move between spot and perp, staking). Entries that credit the account without its involvement (the HYPE genesis allocation, a transfer received, an activation fee) do not count. Why: these are the accounts where "has it ever signed?" is a real question. Wallets that still show nothing and hold at least $10,000 get one more read, `userFills`, because spot trades appear in fills but not in the ledger and the leaderboard's volume figure is perp only. Any fill counts as trading history. Verified and probable wallets count as having a trading history by construction, because the herd screen that selected them requires a record of fills.
6. **Classify each wallet** with the rules in [`qexp/classify.py`](qexp/classify.py), tested in [`tests/`](tests):
   - **not a key**: a contract, vault, sub-account or agent address;
   - **exposed, proven**: a specific trace exists (approved agent, HyperEVM transaction, multisig conversion, account-initiated ledger entry);
   - **exposed, inferred**: no single trace read, but the account has traded or holds positions, which cannot happen without signed orders;
   - **none shown**: nothing we read says this key has signed.
7. **Add up by tier**, by size, and by control type. Exposed open interest and value are the sums of the wallets classed as exposed (proven plus inferred). We also keep proven on its own, because it is the strict lower bound.
8. **Compare with the venue.** Total open interest comes from `metaAndAssetCtxs`. Every long has a matching short, so the cohort's long-plus-short is compared with twice the venue's open interest.
9. **Track the roadmap.** [`data/sources.json`](data/sources.json) lists every source with the date it was read, and the site's timeline is drawn from them.

The page's **address checker** runs steps 1 to 6 in the browser for one address, using the same rules ported to JavaScript ([`docs/js/classify.js`](docs/js/classify.js), tested against the same cases).

## 7. What public data can and cannot show

**It can show**
- that a key has signed, where an agent approval, a HyperEVM transaction, a multisig conversion or an account-initiated ledger entry exists;
- balances and positions at the time of reading.

**It cannot show**
- that a key has **never** signed. We read a bounded history on two networks. The same key may have signed elsewhere, for example on Arbitrum when depositing, or on Ethereum.
- the agent and multisig status of wallets outside the evidence pass (the site gives the coverage).
- agent wallets that were approved earlier but have since expired or been pruned [S8]. They still mean the owner key signed once, but we only see current ones.
- who owns an address, how its key is stored, or whether a key is in a hardware wallet, an MPC wallet or a hot server.
- positions on HIP-3 builder-deployed exchanges. Only the main perp exchange is read.
- whether a wallet is one person or many, or whether one person controls several wallets in the cohort.
- when a quantum computer capable of this will exist. Nobody knows. The sources give resource estimates and policy deadlines, not a date.

**Selection effects.** The verified and probable tiers were chosen because they trade, so they will be exposed. The leaderboard and largest-accounts tiers are chosen by profit and size. None of these is a random sample of Hyperliquid users, and this project does not claim to measure all users.

**Value is not risk.** Large sums may sit behind exposed keys that are safe in practice, for example because the owner will migrate in time. The numbers are a measure of the size of the problem, not of anyone's loss.

## 8. Timelines, with sources

| Date | Event | Source |
|---|---|---|
| 21 Aug 2026 | Google Quantum AI paper: secp256k1 could be broken with at most 1,200 to 1,450 logical qubits, under 500,000 physical qubits on assumed hardware, in about 18 to 23 minutes. A resource estimate for a machine that does not exist. | [S5] |
| 11 Oct 2026 | Solana test cluster runs post-quantum signatures | [S3] |
| 27 Oct 2026 | NIST IR 8547 final: ECDSA deprecated after 2030, disallowed after 2035 | [S6] |
| 4 Dec 2026 | Hyperliquid: post-quantum migration is a top priority; technical proposal expected Q1 2027, then testnet and mainnet; no scheme chosen | [S1][S2] |
| Q1 2027 | Hyperliquid technical proposal due | [S2] |
| 31 Mar 2027 | Solana target: post-quantum asset security on mainnet | [S3] |
| End 2027 | Solana target: post-quantum consensus (Quantumglow) | [S3] |

The full source list with the exact claim each one supports is in [`data/sources.json`](data/sources.json). The Hyperliquid statement was read through press coverage and a mirror of the post, and it matches what DefiLlama summarises.

![Post-quantum timeline](docs/img/roadmap.svg)

## 9. How to reproduce

```
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python -m pytest -q tests          # classification rules
node tests/parity.test.js                    # the browser copy of the rules
python3 -m qexp.cli 0xYourAddress            # one address, read-only
python3 scripts/export_herd_cohort.py ...    # build a cohort (needs the herd database)
python3 scripts/pass1_state.py ...           # then pass2, pass3, pass4
python3 scripts/aggregate.py ...             # writes data/results.json and data/wallets.csv
python3 scripts/build_site.py                # writes docs/index.html
```

Addresses in `data/wallets.csv` are shortened (first six and last four characters). The per-wallet figures are public on-chain facts, but the file is a summary, not a watch list.

## 10. Safety

The code has no signing library, no key input, and no call to the exchange endpoint. The checker rejects anything that is not a 42-character address. If you ever see a tool asking for a private key or seed phrase to "check quantum exposure", it is a scam.
