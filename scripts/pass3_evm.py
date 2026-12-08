"""Pass 3: HyperEVM nonce and code per eligible address. Resumable JSONL. Public RPC allows 100 requests/min."""
import csv, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qexp.hl import Evm

elig, out = sys.argv[1], sys.argv[2]
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
done = set()
if os.path.exists(out):
    for l in open(out):
        try: done.add(json.loads(l)["address"])
        except Exception: pass
rows = [r["address"] for r in csv.DictReader(open(elig))][:limit]
rows = [a for a in rows if a not in done]
evm = Evm(60)

def work(a):
    try:
        n, code = evm.nonce_and_code(a)
        return {"address": a, "nonce": n, "code": code[:10] if code else code, "t": int(time.time())}
    except Exception as e:
        print("fail", a[:10], e, flush=True); return None

n = 0
with open(out, "a") as f, ThreadPoolExecutor(4) as ex:
    for fut in as_completed([ex.submit(work, x) for x in rows]):
        o = fut.result()
        if o is None: continue
        f.write(json.dumps(o) + "\n"); f.flush(); n += 1
        if n % 100 == 0: print(n, len(rows) - n, flush=True)
print("done", n)
