"""Enrich BSC candidates via public RPC (no explorer API available on these keys):
   code + bytecode-selector logic scan + balances. Adds to enriched.json."""
import json, sys, hashlib
from lib import CHAINS, MAJORS
from sel_scan import scan_bytecode
from evm import (bsc_getcode, bsc_native, bsc_erc20_balance, bsc_symbol, bsc_decimals)

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")
CH = "bsc"
MINIMAL_PROXY_MARK = "363d3d373d3d3d363d73"

BSC = CHAINS["bsc"]
WBNB = BSC["wnative"]; USDT = BSC["stable"]; USDC = BSC["stable2"]
BUSD = "0xe9e7cea3dedca5984780bafc599bd69add087d56"
BTCB = "0x7130d2a12b9bcbfae4f2634d864a1ee1ce3ead9c"


def main():
    gt_rows = json.load(open(f"{OUT}/raw_gt.json"))
    llama_rows = json.load(open(f"{OUT}/llama_addrs.json"))
    enriched = json.load(open(f"{OUT}/enriched.json"))

    gt_ctx = {d["address"]: d for d in gt_rows if d["chain"] == CH}
    llama_ctx = {}
    for r in llama_rows:
        if CH in r["target_chains"]:
            llama_ctx.setdefault(r["address"], []).append(r)
    addrs = list(dict.fromkeys(list(gt_ctx) + list(llama_ctx)))
    print(f"bsc candidate addrs: {len(addrs)}", file=sys.stderr)

    done = 0
    for addr in addrs:
        key = f"{CH}:{addr}"
        if key in enriched and enriched[key].get("_complete"):
            continue
        code = bsc_getcode(addr)
        if not code or code == "0x":
            continue  # not a contract (or dead)
        raw = code[2:] if code.startswith("0x") else code
        code_hash = hashlib.sha256(raw.encode()).hexdigest()[:16]
        # minimal-proxy (clone) detection
        clone_impl = None
        if MINIMAL_PROXY_MARK in raw:
            idx = raw.find(MINIMAL_PROXY_MARK) + len(MINIMAL_PROXY_MARK)
            clone_impl = "0x" + raw[idx:idx + 40]
            impl_code = bsc_getcode(clone_impl)
            if impl_code and impl_code != "0x":
                raw_scan = impl_code[2:]
                code_hash = hashlib.sha256(raw_scan.encode()).hexdigest()[:16]
            else:
                raw_scan = raw
        else:
            raw_scan = raw
        groups = scan_bytecode(raw_scan)
        # balances
        nat = bsc_native(addr)
        wn = bsc_erc20_balance(WBNB, addr)
        usdt = bsc_erc20_balance(USDT, addr)
        usdc = bsc_erc20_balance(USDC, addr)
        busd = bsc_erc20_balance(BUSD, addr)
        btcb = bsc_erc20_balance(BTCB, addr)
        src = "gt" if addr in gt_ctx else "llama"
        own = bsc_erc20_balance(addr, addr) if src == "gt" else 0
        sym = bsc_symbol(addr)
        dec = bsc_decimals(addr)
        verbs = sorted(groups.keys())
        rec = {
            "chain": CH, "address": addr, "source": src,
            "creation": {"creator": None, "ts": None, "factory": "",
                         "clone_impl": clone_impl},
            "feats": {"verified": False, "name": sym, "proxy": bool(clone_impl),
                      "impl": clone_impl, "custom_verbs": verbs,
                      "selector_groups": groups, "code_hash": code_hash,
                      "decimals": dec, "is_bare": (len(groups) == 0)},
            "bal": {"native_wei": str(nat), "wnative": str(wn), "stable": str(usdt),
                    "stable2": str(usdc), "busd": str(busd), "btcb": str(btcb),
                    "own": str(own)},
            "native_price": None, "_complete": True,
        }
        if src == "gt":
            rec["gt"] = gt_ctx.get(addr)
        else:
            rec["llama"] = llama_ctx.get(addr)
        enriched[key] = rec
        done += 1
        if done % 8 == 0:
            json.dump(enriched, open(f"{OUT}/enriched.json", "w"), indent=1)
            print(f"  ...{done}", file=sys.stderr)

    json.dump(enriched, open(f"{OUT}/enriched.json", "w"), indent=1)
    print(f"bsc done. total enriched now {len(enriched)}")


if __name__ == "__main__":
    main()
