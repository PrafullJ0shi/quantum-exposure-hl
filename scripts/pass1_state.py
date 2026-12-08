"""Pass 1: one clearinghouseState call (weight 2) per address. Resumable. Writes JSONL."""
import csv, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.hl import Info

cohort, out = sys.argv[1], sys.argv[2]
rate = int(sys.argv[3]) if len(sys.argv) > 3 else 450
done = set()
if os.path.exists(out):
    for l in open(out):
        try: done.add(json.loads(l)["address"])
        except Exception: pass
addrs = [r["address"] for r in csv.DictReader(open(cohort)) if r["address"] not in done]
info = Info(rate)

def work(a):
    try:
        return a, info.state(a)
    except Exception as e:
        print("fail", a[:10], e, flush=True)
        return a, None

t0 = time.time(); n = 0
with open(out, "a") as f, ThreadPoolExecutor(12) as ex:
    for a, s in ex.map(work, addrs):
        if s is None: continue
        f.write(json.dumps({"address": a, "t": int(time.time()), "state": s}) + "\n"); f.flush()
        n += 1
        if n % 200 == 0: print(n, len(addrs) - n, f"{time.time()-t0:.0f}s", flush=True)
print("done", n)
