"""Pass 3: HyperEVM nonce and code per eligible address, 10 addresses per request. Resumable JSONL.
The public RPC allows 100 requests per minute; we use at most 40."""
import csv, json, os, sys, time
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
evm = Evm(40)
n = 0
with open(out, "a") as f:
    for i in range(0, len(rows), 10):
        chunk = rows[i:i + 10]
        try:
            res = evm.batch(chunk)
        except Exception as e:
            print("fail batch", i, e, flush=True); time.sleep(10); continue
        for a, (nonce, code) in res.items():
            f.write(json.dumps({"address": a, "nonce": nonce, "code": code[:10] if code else code, "t": int(time.time())}) + "\n")
        f.flush(); n += len(chunk)
        if n % 100 == 0: print(n, len(rows) - n, flush=True)
print("done", n)
