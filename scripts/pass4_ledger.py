"""Pass 4: userNonFundingLedgerUpdates (weight 20) for eligible addresses with no trading history
on the public leaderboard (all-time volume 0) and no open positions. These are the accounts where
'has it signed anything?' is a real question. Up to 3 pages of 500. Resumable JSONL."""
import csv, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.hl import Info

elig, lbfile, out = sys.argv[1:4]
rate = int(sys.argv[4]) if len(sys.argv) > 4 else 400
lb = {r["ethAddress"].lower(): dict(r["windowPerformances"])["allTime"]["vlm"] for r in json.load(open(lbfile))["leaderboardRows"]}
done = set()
if os.path.exists(out):
    for l in open(out):
        try: done.add(json.loads(l)["address"])
        except Exception: pass
rows = [r["address"] for r in csv.DictReader(open(elig)) if float(r["oi"]) == 0 and float(lb.get(r["address"], 0)) == 0]
rows = [a for a in rows if a not in done]
print(len(rows), "to read", flush=True)
info = Info(rate)

def work(a):
    try:
        ups, start = [], 0
        for _ in range(3):
            page = info.call("userNonFundingLedgerUpdates", user=a, startTime=start)
            ups += page
            if len(page) < 500: break
            start = page[-1]["time"] + 1
        return {"address": a, "updates": ups, "t": int(time.time())}
    except Exception as e:
        print("fail", a[:10], e, flush=True); return None

n = 0
with open(out, "a") as f, ThreadPoolExecutor(8) as ex:
    for fut in as_completed([ex.submit(work, x) for x in rows]):
        o = fut.result()
        if o is None: continue
        f.write(json.dumps(o) + "\n"); f.flush(); n += 1
        if n % 50 == 0: print(n, flush=True)
print("done", n)
