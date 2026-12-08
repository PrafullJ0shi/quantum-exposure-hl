"""Pass 2: extraAgents + userToMultiSigSigners (weight 20 each) per eligible address, largest first.
userRole (weight 60) only for the biggest accounts. Resumable JSONL."""
import csv, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.hl import Info

elig, out = sys.argv[1], sys.argv[2]
rate = int(sys.argv[3]) if len(sys.argv) > 3 else 600
limit = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9
ROLE_VALUE, ROLE_OI = 50_000_000, 10_000_000
done = set()
if os.path.exists(out):
    for l in open(out):
        try: done.add(json.loads(l)["address"])
        except Exception: pass
rows = [r for r in csv.DictReader(open(elig))][:limit]
rows = [r for r in rows if r["address"] not in done]
info = Info(rate)

def work(r):
    a = r["address"]
    try:
        o = {"address": a, "agents": info.agents(a), "multisig": info.multisig(a)}
        if float(r["value"]) >= ROLE_VALUE or float(r["oi"]) >= ROLE_OI:
            o["role"] = info.role(a)
        o["t"] = int(time.time())
        return o
    except Exception as e:
        print("fail", a[:10], e, flush=True)
        return None

t0 = time.time(); n = 0
with open(out, "a") as f, ThreadPoolExecutor(10) as ex:
    for fut in as_completed([ex.submit(work, x) for x in rows]):
        o = fut.result()
        if o is None: continue
        f.write(json.dumps(o) + "\n"); f.flush(); n += 1
        if n % 50 == 0: print(n, len(rows) - n, f"{time.time()-t0:.0f}s", flush=True)
print("done", n)
