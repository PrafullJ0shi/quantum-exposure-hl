"""Minimal read-only client for Hyperliquid's public info API and the HyperEVM JSON-RPC.

Nothing here signs, holds a key, or calls the exchange endpoint. Every request is a POST to
/info or to the public JSON-RPC, and every one is paced by a weight budget (the info API
allows 1200 weight per minute per IP; see METHOD.md for the weights used).
"""
import json, threading, time, urllib.request, urllib.error

INFO_URL = "https://api.hyperliquid.xyz/info"
EVM_URL = "https://rpc.hyperliquid.xyz/evm"

# Documented weights (docs: rate-limits-and-user-limits). Everything not listed costs 20.
WEIGHTS = {"clearinghouseState": 2, "allMids": 2, "spotClearinghouseState": 2, "userRole": 60}


class Pacer:
    """Spend at most `per_minute` units in any rolling minute. Thread-safe."""

    def __init__(self, per_minute):
        self.rate = per_minute / 60.0
        self.allow = float(per_minute) / 6  # small initial burst
        self.cap = max(float(per_minute) / 3, 61.0)
        self.t = time.monotonic()
        self.lock = threading.Lock()

    def take(self, cost):
        # The lock is held while waiting, so callers are served in arrival order and a large
        # request (weight 60) cannot be starved by a stream of small ones.
        with self.lock:
            while True:
                now = time.monotonic()
                self.allow = min(self.cap, self.allow + (now - self.t) * self.rate)
                self.t = now
                if self.allow >= cost:
                    self.allow -= cost
                    return
                time.sleep(min((cost - self.allow) / self.rate, 5))


def _post(url, payload, timeout=30, tries=6):
    data = json.dumps(payload).encode()
    delay = 2.0
    for i in range(tries):
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "quantum-exposure-hl/0.1 (read-only research)"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(delay); delay = min(delay * 2, 60); continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if i < tries - 1:
                time.sleep(delay); delay = min(delay * 2, 60); continue
            raise


class Info:
    def __init__(self, per_minute=450):
        self.pacer = Pacer(per_minute)

    def call(self, typ, **kw):
        self.pacer.take(WEIGHTS.get(typ, 20))
        return _post(INFO_URL, {"type": typ, **kw})

    def state(self, addr):
        return self.call("clearinghouseState", user=addr)

    def agents(self, addr):
        return self.call("extraAgents", user=addr)

    def multisig(self, addr):
        return self.call("userToMultiSigSigners", user=addr)

    def role(self, addr):
        return self.call("userRole", user=addr)

    def rate_limit(self, addr):
        return self.call("userRateLimit", user=addr)


class Evm:
    """HyperEVM JSON-RPC. The public endpoint allows 100 requests per minute."""

    def __init__(self, per_minute=80):
        self.pacer = Pacer(per_minute)

    def nonce_and_code(self, addr):
        return self.batch([addr])[addr]

    def batch(self, addrs):
        """Up to 10 addresses per HTTP request (the node allows 20 calls per batch)."""
        assert len(addrs) <= 10
        self.pacer.take(1)
        calls = []
        for i, a in enumerate(addrs):
            calls.append({"jsonrpc": "2.0", "id": 2 * i, "method": "eth_getTransactionCount", "params": [a, "latest"]})
            calls.append({"jsonrpc": "2.0", "id": 2 * i + 1, "method": "eth_getCode", "params": [a, "latest"]})
        out = _post(EVM_URL, calls)
        if isinstance(out, dict):
            raise RuntimeError(out.get("error"))
        by = {o["id"]: o.get("result") for o in out}
        return {a: (int(by[2 * i], 16), by[2 * i + 1]) for i, a in enumerate(addrs)}
