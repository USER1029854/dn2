"""Enrich Base candidates via Blockscout (creation+source+native). Adds to enriched.json."""
import json, sys
from lib import CHAINS, days_since_ts
from classify import classify_source
from evm import bs_creation, bs_source, bs_coin_balance, bs_block_time

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")
CH = "base"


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
    print(f"base candidate addrs: {len(addrs)}", file=sys.stderr)
    creation = bs_creation(CH, addrs)
    print(f"exist on base: {len(creation)}", file=sys.stderr)

    done = 0
    blk_time_cache = {}
    for addr, info in creation.items():
        key = f"{CH}:{addr}"
        if key in enriched and enriched[key].get("_complete"):
            continue
        # age via block timestamp
        blk = info.get("block")
        ts = None
        if blk:
            if blk not in blk_time_cache:
                blk_time_cache[blk] = bs_block_time(CH, blk)
            ts = blk_time_cache[blk]
        info["ts"] = str(ts) if ts else None
        # source
        js = bs_source(CH, addr)
        feats = classify_source(js) if js else {"verified": False}
        if feats.get("proxy") and feats.get("impl"):
            ji = bs_source(CH, feats["impl"])
            if ji:
                impl_feats = classify_source(ji)
                feats["impl_name"] = impl_feats.get("name")
                feats["impl_verified"] = impl_feats.get("verified")
                feats["custom_verbs"] = sorted(set(feats.get("custom_verbs", [])) | set(impl_feats.get("custom_verbs", [])))
                feats["nonstd_funcs"] = sorted(set(feats.get("nonstd_funcs", [])) | set(impl_feats.get("nonstd_funcs", [])))[:40]
                feats["is_bare"] = impl_feats.get("is_bare")
                if impl_feats.get("src_hash"):
                    feats["src_hash"] = impl_feats["src_hash"]
        nat, _ = bs_coin_balance(CH, addr)
        src = "gt" if addr in gt_ctx else "llama"
        rec = {"chain": CH, "address": addr, "source": src, "creation": info,
               "feats": feats,
               "bal": {"native_wei": str(nat), "wnative": "0", "stable": "0",
                       "stable2": "0", "own": "0"},
               "native_price": CHAINS[CH] and None, "_complete": True}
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
    print(f"base done. total enriched now {len(enriched)}")


if __name__ == "__main__":
    main()
