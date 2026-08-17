"""Blockscout (eth/arb/base) + BSC RPC helpers."""
from lib import http_get, http_post

BLOCKSCOUT = {
    "ethereum": "https://eth.blockscout.com",
    "arbitrum": "https://arbitrum.blockscout.com",
    "base": "https://base.blockscout.com",
}
BSC_RPCS = ["https://bsc-dataseed.bnbchain.org",
            "https://bsc-dataseed1.defibit.io",
            "https://bsc.publicnode.com",
            "https://binance.llamarpc.com"]
EVM_RPCS = {
    "ethereum": ["https://eth.llamarpc.com", "https://rpc.ankr.com/eth", "https://ethereum.publicnode.com"],
    "arbitrum": ["https://arb1.arbitrum.io/rpc", "https://arbitrum.llamarpc.com", "https://arbitrum-one.publicnode.com"],
    "base": ["https://mainnet.base.org", "https://base.llamarpc.com", "https://base.publicnode.com"],
    "bsc": BSC_RPCS,
}


def rpc_chain(chain, method, params):
    import json as _j
    body = _j.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1})
    for url in EVM_RPCS.get(chain, []):
        r = http_post(url, body, kind="rpc", tries=2)
        if isinstance(r, dict) and "result" in r:
            return r["result"]
    return None


def evm_getcode(chain, addr):
    return rpc_chain(chain, "eth_getCode", [addr, "latest"])


# ---------- Blockscout ----------
def bs_api(chain, params):
    host = BLOCKSCOUT[chain]
    q = "&".join(f"{k}={v}" for k, v in params.items())
    return http_get(f"{host}/api?{q}", kind="bs")


def bs_source(chain, addr):
    j = bs_api(chain, {"module": "contract", "action": "getsourcecode", "address": addr})
    if j and isinstance(j.get("result"), list) and j["result"]:
        return j["result"][0]
    return None


def bs_creation(chain, addrs):
    out = {}
    for i in range(0, len(addrs), 5):
        batch = addrs[i:i + 5]
        j = bs_api(chain, {"module": "contract", "action": "getcontractcreation",
                           "contractaddresses": ",".join(batch)})
        if j and isinstance(j.get("result"), list):
            for r in j["result"]:
                a = (r.get("contractAddress") or "").lower()
                out[a] = {"creator": r.get("contractCreator"),
                          "ts": r.get("timestamp"),  # may be absent on blockscout
                          "block": r.get("blockNumber"),
                          "factory": r.get("contractFactory") or ""}
    return out


def bs_block_time(chain, block):
    """Return unix seconds for a block number (via Blockscout v2), or None."""
    from datetime import datetime, timezone
    j = http_get(f"{BLOCKSCOUT[chain]}/api/v2/blocks/{block}", kind="bs")
    try:
        iso = j.get("timestamp")
        return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())
    except Exception:
        return None


def bs_coin_balance(chain, addr):
    j = http_get(f"{BLOCKSCOUT[chain]}/api/v2/addresses/{addr}", kind="bs")
    try:
        return int(j.get("coin_balance") or 0), j
    except Exception:
        return 0, (j or {})


def bs_token_balances(chain, addr):
    """Return list of {sym, addr, amt, usd, type} for all held tokens."""
    j = http_get(f"{BLOCKSCOUT[chain]}/api/v2/addresses/{addr}/token-balances", kind="bs")
    out = []
    if isinstance(j, list):
        for t in j:
            tok = t.get("token") or {}
            try:
                dec = int(tok.get("decimals") or 0)
            except Exception:
                dec = 0
            try:
                val = int(t.get("value") or 0)
            except Exception:
                val = 0
            amt = val / (10 ** dec) if dec else val
            rate = tok.get("exchange_rate")
            usd = amt * float(rate) if rate else None
            out.append({"sym": tok.get("symbol"), "addr": (tok.get("address_hash") or tok.get("address") or "").lower(),
                        "amt": amt, "usd": usd, "type": tok.get("type")})
    return out


# ---------- BSC RPC ----------
def rpc(method, params):
    import json as _j
    body = _j.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1})
    for url in BSC_RPCS:
        r = http_post(url, body, kind="rpc", tries=2)
        if isinstance(r, dict) and "result" in r:
            return r["result"]
    return None


def bsc_getcode(addr):
    return rpc("eth_getCode", [addr, "latest"])


def bsc_native(addr):
    r = rpc("eth_getBalance", [addr, "latest"])
    try:
        return int(r, 16)
    except Exception:
        return 0


def _pad(addr):
    return addr.lower().replace("0x", "").rjust(64, "0")


def bsc_erc20_balance(token, holder):
    data = "0x70a08231" + _pad(holder)
    r = rpc("eth_call", [{"to": token, "data": data}, "latest"])
    try:
        return int(r, 16)
    except Exception:
        return 0


def _decode_str(hexstr):
    if not hexstr or hexstr in ("0x", None):
        return None
    h = hexstr[2:] if hexstr.startswith("0x") else hexstr
    try:
        if len(h) == 64:  # bytes32
            return bytes.fromhex(h).rstrip(b"\x00").decode("utf-8", "ignore") or None
        # dynamic string: [offset][len][data]
        length = int(h[64:128], 16)
        data = h[128:128 + length * 2]
        return bytes.fromhex(data).decode("utf-8", "ignore") or None
    except Exception:
        return None


def bsc_symbol(token):
    return _decode_str(rpc("eth_call", [{"to": token, "data": "0x95d89b41"}, "latest"]))


def bsc_decimals(token):
    r = rpc("eth_call", [{"to": token, "data": "0x313ce567"}, "latest"])
    try:
        return int(r, 16)
    except Exception:
        return 18
