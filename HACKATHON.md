# Quantum Solana: entry checklist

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
- [ ] Repo public: https://github.com/PrafullJ0shi/quantum-exposure-hl
- [ ] Live demo: https://prafullj0shi.github.io/quantum-exposure-hl/
- [ ] Optional 90-second video link.
- [ ] X post published, link copied into the description.
- [ ] Description says what is existing and what was added during the hackathon.
- [ ] Numbers on the site re-read on the day (`scripts/` passes, then `build_site.py`).
- [ ] Submitted before Thu 17 Dec 02:30 IST (confirm in the form).

## Draft X post (not posted)

Every Hyperliquid trader who has signed an order has already shown their public key. I measured it: 99% of the $2.4B open across 2,498 top wallets sits behind a key that has signed. Read-only, public data, with the post-quantum timeline.

https://prafullj0shi.github.io/quantum-exposure-hl/

Characters: about 262, with the link counted as 23. Add the hackathon account tag and the repo link in a reply, and update the numbers if the data is re-read. If the Solana module is built, add one line saying so before posting; do not claim it earlier.

## Draft project description (not submitted)

> quantum-exposure-hl measures how much Hyperliquid open interest and account value sits behind public keys that have already signed in public, which is the precondition for a future quantum attack, and tracks the post-quantum roadmap. It reads public data only, holds no keys, and explains the method in plain words (METHOD.md). Existing before the hackathon: the Hyperliquid scanner, method and site (commit history in the repo, 8 Dec 2026). Added during the hackathon: [list the Solana module and comparison commits here]. Open-source components: none beyond the standard library; fonts are SIL OFL. X post: [link]. Not financial advice, not an audit.
