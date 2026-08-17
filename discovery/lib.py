"""Shared helpers for DeFi contract discovery.

All HTTP goes through curl (subprocess) because the shell's curl already
picks up the agent proxy + CA bundle correctly.
"""
import os, json, subprocess, time, sys, re
from datetime import datetime, timezone

ES_KEY = os.environ.get("ETHERSCAN_KEY", "")
BS_KEY = os.environ.get("BLOCKSCOUT_KEY", "")

CHAINS = {
    "ethereum": {"id": 1,     "gt": "eth",      "native": "ETH",
                 "wnative": "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2",
                 "stable":  "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
                 "stable2": "0xdac17f958d2ee523a2206206994597c13d831ec7"},
    "bsc":      {"id": 56,    "gt": "bsc",      "native": "BNB",
                 "wnative": "0xbb4cdb9cbd36b01bd1cbaebf2de08d9173bc095c",
                 "stable":  "0x55d398326f99059ff775485246999027b3197955",
                 "stable2": "0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d"},
    "arbitrum": {"id": 42161, "gt": "arbitrum", "native": "ETH",
                 "wnative": "0x82af49447d8a07e3bd95bd0d56f35241523fbab1",
                 "stable":  "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                 "stable2": "0xfd086bc7cd5c481dcc9c85ebe478a1c0b69fcbb9"},
    "base":     {"id": 8453,  "gt": "base",     "native": "ETH",
                 "wnative": "0x4200000000000000000000000000000000000006",
                 "stable":  "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913",
                 "stable2": "0x50c5725949a6f0c72e6c4a641f24049a917db0cb"},
}

# Major / blue-chip tokens per chain -> symbol (lowercased addrs). Used to
# (a) skip them as "base" candidates and (b) recognise a *real* quote asset.
MAJORS = {
    "ethereum": {
        "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2": "WETH",
        "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": "USDC",
        "0xdac17f958d2ee523a2206206994597c13d831ec7": "USDT",
        "0x6b175474e89094c44da98b954eedeac495271d0f": "DAI",
        "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599": "WBTC",
        "0x853d955acef822db058eb8505911ed77f175b99e": "FRAX",
    },
    "bsc": {
        "0xbb4cdb9cbd36b01bd1cbaebf2de08d9173bc095c": "WBNB",
        "0x55d398326f99059ff775485246999027b3197955": "USDT",
        "0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d": "USDC",
        "0xe9e7cea3dedca5984780bafc599bd69add087d56": "BUSD",
        "0x7130d2a12b9bcbfae4f2634d864a1ee1ce3ead9c": "BTCB",
        "0x2170ed0880ac9a755fd29b2688956bd959f933f8": "ETH",
    },
    "arbitrum": {
        "0x82af49447d8a07e3bd95bd0d56f35241523fbab1": "WETH",
        "0xaf88d065e77c8cc2239327c5edb3a432268e5831": "USDC",
        "0xff970a61a04b1ca14834a43f5de4533ebddb5cc8": "USDC.e",
        "0xfd086bc7cd5c481dcc9c85ebe478a1c0b69fcbb9": "USDT",
        "0x912ce59144191c1204e64559fe8253a0e49e6548": "ARB",
        "0x2f2a2543b76a4166549f7aab2e75bef0aefc5b0f": "WBTC",
    },
    "base": {
        "0x4200000000000000000000000000000000000006": "WETH",
        "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": "USDC",
        "0xd9aaec86b65d86f6a7b5b1b0c42ffa531710b6ca": "USDbC",
        "0x50c5725949a6f0c72e6c4a641f24049a917db0cb": "DAI",
        "0xcbb7c0000ab88b473b1f5afd9ef808440eed33bf": "cbBTC",
    },
}

_last = {"es": 0.0, "gt": 0.0, "llama": 0.0, "bs": 0.0, "rpc": 0.0}
_MIN = {"es": 0.26, "gt": 2.3, "llama": 0.3, "bs": 0.25, "rpc": 0.10}


def _throttle(kind):
    dt = time.time() - _last[kind]
    if dt < _MIN[kind]:
        time.sleep(_MIN[kind] - dt)
    _last[kind] = time.time()


def http_get(url, kind="es", accept_json=True, tries=4):
    for i in range(tries):
        _throttle(kind)
        cmd = ["curl", "-s", "--max-time", "45"]
        if accept_json:
            cmd += ["-H", "Accept: application/json"]
        cmd.append(url)
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
            txt = r.stdout.strip()
        except Exception as e:
            txt = ""
        if not txt:
            time.sleep(2 * (i + 1))
            continue
        try:
            j = json.loads(txt)
        except Exception:
            # non-JSON (rate-limit HTML etc.)
            time.sleep(3 * (i + 1))
            continue
        # Etherscan rate-limit detection
        if isinstance(j, dict) and str(j.get("message", "")).upper() == "NOTOK" \
           and "rate limit" in str(j.get("result", "")).lower():
            time.sleep(2 * (i + 1))
            continue
        return j
    return None


def http_text(url, kind="llama", tries=3):
    """Fetch raw text (non-JSON), e.g. adapter source or remote config."""
    for i in range(tries):
        _throttle(kind)
        try:
            r = subprocess.run(["curl", "-s", "--max-time", "45", url],
                               capture_output=True, text=True)
            txt = r.stdout
        except Exception:
            txt = ""
        if txt and txt.strip():
            return txt
        time.sleep(2 * (i + 1))
    return None


def http_post(url, body, kind="rpc", tries=4):
    for i in range(tries):
        _throttle(kind)
        try:
            r = subprocess.run(["curl", "-s", "--max-time", "40",
                                "-X", "POST", url,
                                "-H", "Content-Type: application/json",
                                "-d", body], capture_output=True, text=True)
            txt = r.stdout.strip()
        except Exception:
            txt = ""
        if txt:
            try:
                return json.loads(txt)
            except Exception:
                pass
        time.sleep(1 * (i + 1))
    return None


def es(chainid, params, tries=4):
    """Etherscan V2 unified endpoint."""
    q = "&".join(f"{k}={v}" for k, v in params.items())
    url = f"https://api.etherscan.io/v2/api?chainid={chainid}&{q}&apikey={ES_KEY}"
    return http_get(url, kind="es", tries=tries)


def gt(path, tries=4):
    url = f"https://api.geckoterminal.com/api/v2/{path}"
    return http_get(url, kind="gt", tries=tries)


def llama(url, tries=4):
    return http_get(url, kind="llama", tries=tries)


def now_utc():
    return datetime.now(timezone.utc)


def days_since_iso(iso):
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return (now_utc() - dt).total_seconds() / 86400.0
    except Exception:
        return None


def days_since_ts(ts):
    try:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return (now_utc() - dt).total_seconds() / 86400.0
    except Exception:
        return None


def split_id(tid):
    # 'base_0xabc...' -> '0xabc...'
    return tid.split("_", 1)[1].lower() if "_" in tid else tid.lower()
