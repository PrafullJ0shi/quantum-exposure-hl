"""Build the cohort file (address,tier) used for the published run.

Reads, read-only:
  * the herd-of-top-traders screening table (fastscan.sqlite): verified and probable traders
  * Hyperliquid's public leaderboard file: top accounts by 30-day PnL and by account value

Tiers, in priority order (an address is counted once, in the first tier it fits):
  verified      strict pass of the herd screen
  probable      scored pass of the herd screen
  leaderboard   top 500 accounts by 30-day PnL on the public leaderboard
  whales        top 200 accounts by account value on the public leaderboard

Usage: python3 scripts/export_herd_cohort.py HERD_DB LEADERBOARD_JSON OUT_CSV [EXCLUDE_TXT]
EXCLUDE_TXT holds one address or address prefix per line; matches are dropped.
"""
import csv, json, sqlite3, sys

def main(db, lb, out, excl=None):
    prefixes = []
    if excl:
        prefixes = [l.strip().lower() for l in open(excl) if l.strip() and not l.startswith('#')]
    def skip(a):
        return any(a.startswith(p) for p in prefixes)

    rows = {}
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True, timeout=60)
    for a, st in con.execute("select address,status from wallets where status in ('real_human','probable')"):
        a = a.lower()
        if skip(a):
            continue
        rows[a] = 'verified' if st == 'real_human' else 'probable'
    n_v = sum(1 for t in rows.values() if t == 'verified'); n_p = len(rows) - n_v

    lbrows = json.load(open(lb))['leaderboardRows']
    def month_pnl(r):
        for k, v in r['windowPerformances']:
            if k == 'month':
                return float(v['pnl'])
        return 0.0
    by_pnl = sorted(lbrows, key=month_pnl, reverse=True)
    by_val = sorted(lbrows, key=lambda r: float(r['accountValue']), reverse=True)
    n_l = n_w = 0
    for r in by_pnl[:500]:
        a = r['ethAddress'].lower()
        if a not in rows and not skip(a):
            rows[a] = 'leaderboard'; n_l += 1
    for r in by_val[:200]:
        a = r['ethAddress'].lower()
        if a not in rows and not skip(a):
            rows[a] = 'whales'; n_w += 1
    with open(out, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['address', 'tier'])
        for a, t in rows.items():
            w.writerow([a, t])
    print(f'verified {n_v}, probable {n_p}, leaderboard-only {n_l}, whales-only {n_w}, total {len(rows)}')

if __name__ == '__main__':
    main(*sys.argv[1:])
