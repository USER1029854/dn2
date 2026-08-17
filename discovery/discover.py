"""Stage 1: discovery.

Source A: GeckoTerminal new_pools + trending_pools per chain -> recent tokens
          with real traded liquidity (backbone; addresses guaranteed).
Source B: DefiLlama recently-listed protocols on target chains with TVL floor
          -> pointers for the tokenless-protocol / bridge / vault buckets.
Writes raw_gt.json and raw_llama.json.
"""
import json, sys
from collections import defaultdict
from lib import CHAINS, MAJORS, gt, llama, days_since_iso, split_id, now_utc

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")

GT_RESERVE_FLOOR = 20000.0   # cast wide; real-money confirmed later on-chain
GT_MAX_AGE_DAYS = 30.0


def parse_sym(name, idx):
    try:
        part = name.split("/")[idx].strip()
        # strip trailing fee tag like "1%" or "0.3%"
        return part.split(" ")[0]
    except Exception:
        return "?"


def discover_gt():
    cand = {}  # (chain, addr) -> dict
    for chain, c in CHAINS.items():
        net = c["gt"]
        majors = MAJORS[chain]
        pages = [("new_pools", p) for p in (1, 2, 3, 4, 5)] + \
                [("trending_pools", p) for p in (1, 2, 3)]
        for kind, p in pages:
            j = gt(f"networks/{net}/{kind}?page={p}")
            if not j or "data" not in j:
                print(f"  [{chain}] {kind} p{p}: no data", file=sys.stderr)
                continue
            n = 0
            for pool in j["data"]:
                try:
                    a = pool["attributes"]
                    rel = pool["relationships"]
                    base = split_id(rel["base_token"]["data"]["id"])
                    quote = split_id(rel["quote_token"]["data"]["id"])
                    dex = rel["dex"]["data"]["id"]
                    name = a.get("name") or "?"
                    reserve = float(a.get("reserve_in_usd") or 0)
                    created = a.get("pool_created_at")
                    price = a.get("base_token_price_usd")
                    fdv = a.get("fdv_usd")
                except Exception:
                    continue
                if base in majors:
                    continue  # base is a blue-chip -> not our target
                quote_is_major = quote in majors
                key = (chain, base)
                d = cand.get(key)
                if d is None:
                    d = cand[key] = {
                        "chain": chain, "address": base,
                        "symbol": parse_sym(name, 0),
                        "max_reserve": 0.0, "best_quote_major": False,
                        "best_quote_sym": None, "earliest_created": created,
                        "price_usd": price, "fdv_usd": fdv,
                        "pools": [], "dexes": set(),
                    }
                d["pools"].append({"name": name, "reserve": reserve,
                                   "quote": quote, "quote_major": quote_is_major,
                                   "dex": dex, "created": created})
                d["dexes"].add(dex)
                if reserve > d["max_reserve"]:
                    d["max_reserve"] = reserve
                    d["best_quote_major"] = quote_is_major
                    d["best_quote_sym"] = MAJORS[chain].get(quote, parse_sym(name, 1))
                    d["price_usd"] = price
                    d["fdv_usd"] = fdv
                # earliest creation
                if created and (d["earliest_created"] is None or created < d["earliest_created"]):
                    d["earliest_created"] = created
                n += 1
            print(f"  [{chain}] {kind} p{p}: {n} pools", file=sys.stderr)

    # filter + finalise
    out = []
    for (chain, addr), d in cand.items():
        age = days_since_iso(d["earliest_created"])
        d["age_days"] = round(age, 2) if age is not None else None
        d["dexes"] = sorted(d["dexes"])
        d["n_pools"] = len(d["pools"])
        if d["max_reserve"] < GT_RESERVE_FLOOR:
            continue
        if age is not None and age > GT_MAX_AGE_DAYS:
            continue
        out.append(d)
    out.sort(key=lambda x: x["max_reserve"], reverse=True)
    return out


DL_CHAIN_MAP = {"ethereum": "ethereum", "bsc": "bsc", "binance": "bsc",
                "arbitrum": "arbitrum", "base": "base"}


def discover_llama():
    prots = llama("https://api.llama.fi/protocols")
    if not isinstance(prots, list):
        print("  llama: no protocol list", file=sys.stderr)
        return []
    now = now_utc().timestamp()
    keep = []
    for p in prots:
        try:
            tvl = p.get("tvl") or 0
            listed = p.get("listedAt")
            chains = [c.lower() for c in (p.get("chains") or [])]
            our = sorted({DL_CHAIN_MAP[c] for c in chains if c in DL_CHAIN_MAP})
        except Exception:
            continue
        if not our or tvl < 100000:
            continue
        age = (now - listed) / 86400.0 if listed else None
        # recently listed OR very small/young; keep <=75d listing window
        if age is None or age > 75:
            continue
        keep.append({
            "slug": p.get("slug"), "name": p.get("name"),
            "category": p.get("category"), "chains": our,
            "tvl": round(tvl), "listed_age_days": round(age, 1),
            "address_field": p.get("address"),
            "url": p.get("url"),
        })
    keep.sort(key=lambda x: x["listed_age_days"])
    return keep


if __name__ == "__main__":
    print("== GeckoTerminal discovery ==", file=sys.stderr)
    gtc = discover_gt()
    json.dump(gtc, open(f"{OUT}/raw_gt.json", "w"), indent=1)
    print(f"GT candidates (reserve>={GT_RESERVE_FLOOR:.0f}, age<={GT_MAX_AGE_DAYS}d): {len(gtc)}")
    by_chain = defaultdict(int)
    for d in gtc:
        by_chain[d["chain"]] += 1
    print("  by chain:", dict(by_chain))

    print("== DefiLlama discovery ==", file=sys.stderr)
    dlc = discover_llama()
    json.dump(dlc, open(f"{OUT}/raw_llama.json", "w"), indent=1)
    print(f"DefiLlama recent protocols (tvl>=100k, listed<=75d): {len(dlc)}")
    bc = defaultdict(int)
    for d in dlc:
        for ch in d["chains"]:
            bc[ch] += 1
    print("  by chain:", dict(bc))
    print("  sample:", [(d["name"], d["category"], d["chains"], d["tvl"], d["listed_age_days"]) for d in dlc[:12]])
