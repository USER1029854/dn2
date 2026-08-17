"""Resolve recent DefiLlama protocols -> money-holding contract addresses via
their public TVL adapter source (the `module` file), plus one remote-config
hop when the adapter delegates address config to a URL.
Writes llama_addrs.json: [{protocol, category, address, target_chains, tvl, listed_age_days, source}]
"""
import json, re, sys
from lib import llama, http_text, MAJORS

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")
dlc = json.load(open(f"{OUT}/raw_llama.json"))

SKIP_CAT = {"CEX", "Chain", "Wallet", "Staking Pool"}  # not custom on-chain money logic
ADDR_RE = re.compile(r'0x[0-9a-fA-F]{40}')
URL_RE = re.compile(r'https?://[^\s\'"`)]+')

# addresses to always drop (native sentinels, dead, helper)
DROP = {
    "0x0000000000000000000000000000000000000000",
    "0x000000000000000000000000000000000000dead",
    "0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
    "0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"[:42],
}
ALL_MAJORS = set()
for m in MAJORS.values():
    ALL_MAJORS |= set(m.keys())

CH_PREFIX = {"ethereum": "ethereum", "base": "base", "arbitrum": "arbitrum",
             "binance": "bsc", "bsc": "bsc"}


def target_chains_from_tvls(cur):
    """Map currentChainTvls -> {our_chain: claimed_usd} for target chains."""
    agg = {}
    for k, v in (cur or {}).items():
        base = k.split("-")[0].lower()  # 'Base-borrowed' -> 'base'
        our = CH_PREFIX.get(base)
        if our:
            agg[our] = agg.get(our, 0) + abs(v or 0)
    return {c: round(a) for c, a in agg.items() if a >= 1000}


def extract_addrs(text, cap=15):
    seen, out = set(), []
    for a in ADDR_RE.findall(text or ""):
        al = a.lower()
        if al in seen:
            continue
        seen.add(al)
        if al in DROP or al in ALL_MAJORS:
            continue
        out.append(al)
        if len(out) >= cap:
            break
    return out


def main():
    results = []
    for d in dlc:
        cat = d.get("category")
        if cat in SKIP_CAT:
            continue
        slug = d["slug"]
        j = llama(f"https://api.llama.fi/protocol/{slug}")
        if not isinstance(j, dict):
            continue
        module = j.get("module")
        tchains = target_chains_from_tvls(j.get("currentChainTvls"))
        # only keep target chains that actually have claimed value
        tchains = {c: v for c, v in tchains.items()
                   if c in ("ethereum", "bsc", "arbitrum", "base")}
        if not tchains:
            continue
        if not module:
            continue
        mod = module if module.endswith(".js") else module.rstrip("/") + "/index.js"
        src = http_text(f"https://raw.githubusercontent.com/DefiLlama/DefiLlama-Adapters/main/projects/{mod}")
        addrs = extract_addrs(src or "")
        source = "adapter"
        # If adapter delegates to a remote config and yielded few addrs, hop once.
        if len(addrs) < 2 and src:
            urls = [u for u in URL_RE.findall(src)
                    if not u.startswith("https://raw.githubusercontent")
                    and "coingecko" not in u and "llama.fi" not in u]
            if urls:
                cfg = http_text(urls[0])
                more = extract_addrs(cfg or "", cap=15)
                if more:
                    addrs = list(dict.fromkeys(addrs + more))[:15]
                    source = "adapter+config"
        for a in addrs:
            results.append({
                "protocol": d["name"], "slug": slug, "category": cat,
                "address": a, "target_chains": tchains,
                "tvl": d["tvl"], "listed_age_days": d["listed_age_days"],
                "source": source, "module": module,
            })
        print(f"  {d['name']:28s} {str(cat):22s} chains={list(tchains)} -> {len(addrs)} addr ({source})",
              file=sys.stderr)
    json.dump(results, open(f"{OUT}/llama_addrs.json", "w"), indent=1)
    print(f"resolved address rows: {len(results)} from {len(set(r['slug'] for r in results))} protocols")


if __name__ == "__main__":
    main()
