"""Stage 2: on-chain enrichment (Etherscan V2). Resumable / checkpointed.

For every candidate (GT token or DefiLlama-resolved protocol contract):
  - getcontractcreation -> creator, timestamp(age), contractFactory(shared-code signal)
  - getsourcecode -> verified?, name, proxy/impl, ABI+source -> custom-logic classification
  - balances -> native + wrapped-native + stables (+ own token for GT) -> "holds money?"
Writes enriched.json keyed by "chain:addr".
"""
import json, sys, hashlib, re
from collections import defaultdict
from lib import CHAINS, MAJORS, es, gt, split_id

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")

STD_ERC20 = {"transfer", "transferfrom", "approve", "balanceof", "totalsupply",
             "allowance", "name", "symbol", "decimals", "increaseallowance",
             "decreaseallowance", "domain_separator", "permit", "nonces",
             "owner", "transferownership", "renounceownership", "mint", "burn",
             "burnfrom", "pause", "unpause", "paused", "cap", "version",
             "eip712domain", "getowner"}

CUSTOM_VERBS = ["claim", "redeem", "stake", "unstake", "harvest", "reward",
                "rebase", "distribut", "borrow", "repay", "liquidat", "vest",
                "bridge", "relay", "collateral", "buyback", "recycle", "settle",
                "deposit", "withdraw", "escrow", "auction", "bond", "stream",
                "payout", "accrue", "compound", "strateg", "vault", "unlock",
                "lock", "swap", "flash", "rollover", "rollOver", "leverage",
                "principal", "coupon", "maturity", "redeemunderlying", "supply",
                "mintwith", "issue", "convert", "wrap", "peg", "oracle", "nav"]


def price_native(chain):
    c = CHAINS[chain]
    j = gt(f"simple/networks/{c['gt']}/token_price/{c['wnative']}")
    try:
        return float(list(j["data"]["attributes"]["token_prices"].values())[0])
    except Exception:
        return None


def get_creation(chainid, addrs):
    """Batched getcontractcreation (<=5). Returns {addr_lower: {...}}."""
    out = {}
    for i in range(0, len(addrs), 5):
        batch = addrs[i:i + 5]
        j = es(chainid, {"module": "contract", "action": "getcontractcreation",
                         "contractaddresses": ",".join(batch)})
        if not j or j.get("status") != "1" or not isinstance(j.get("result"), list):
            continue
        for r in j["result"]:
            a = (r.get("contractAddress") or "").lower()
            out[a] = {
                "creator": r.get("contractCreator"),
                "ts": r.get("timestamp"),
                "block": r.get("blockNumber"),
                "factory": r.get("contractFactory") or "",
            }
    return out


def classify_source(js):
    """js = one element of getsourcecode result. Returns feature dict."""
    src = js.get("SourceCode") or ""
    abi = js.get("ABI") or ""
    name = js.get("ContractName") or ""
    proxy = js.get("Proxy") == "1"
    impl = (js.get("Implementation") or "").lower() or None
    verified = abi and abi != "Contract source code not verified"
    feats = {"verified": bool(verified), "name": name, "proxy": proxy,
             "impl": impl, "compiler": js.get("CompilerVersion"),
             "custom_verbs": [], "nonstd_funcs": [], "is_bare": None,
             "src_hash": None, "src_len": len(src)}
    if not verified:
        return feats
    # ABI function names
    funcs = []
    try:
        for item in json.loads(abi):
            if item.get("type") == "function" and item.get("name"):
                funcs.append(item["name"].lower())
    except Exception:
        pass
    nonstd = sorted(set(f for f in funcs if f not in STD_ERC20))
    feats["nonstd_funcs"] = nonstd[:40]
    low = src.lower()
    verbs = sorted({v for v in CUSTOM_VERBS if v in low})
    feats["custom_verbs"] = verbs
    feats["src_hash"] = hashlib.sha256(re.sub(r"\s+", "", src).encode()).hexdigest()[:16]
    # bare = looks like a token, no custom verbs, no non-standard funcs of substance
    looks_token = ("transfer" in low and ("totalsupply" in low or "decimals" in low))
    strong_custom = bool(set(verbs) - {"lock", "unlock", "swap", "supply", "issue",
                                       "wrap", "convert", "vault", "oracle"})
    feats["is_bare"] = bool(looks_token and not nonstd and not strong_custom)
    return feats


def token_balance(chainid, token, holder):
    j = es(chainid, {"module": "account", "action": "tokenbalance",
                     "contractaddress": token, "address": holder, "tag": "latest"})
    try:
        if j and j.get("status") == "1":
            return int(j["result"])
    except Exception:
        pass
    return 0


def native_balance(chainid, addr):
    j = es(chainid, {"module": "account", "action": "balance",
                     "address": addr, "tag": "latest"})
    try:
        if j and j.get("status") == "1":
            return int(j["result"])
    except Exception:
        pass
    return 0


def main():
    gt_rows = json.load(open(f"{OUT}/raw_gt.json"))
    llama_rows = json.load(open(f"{OUT}/llama_addrs.json"))
    try:
        enriched = json.load(open(f"{OUT}/enriched.json"))
    except Exception:
        enriched = {}

    nprice = {ch: price_native(ch) for ch in CHAINS}
    print("native prices:", nprice, file=sys.stderr)

    # ---- resolve creation ----
    # GT: group by chain
    gt_by_chain = defaultdict(list)
    for d in gt_rows:
        gt_by_chain[d["chain"]].append(d["address"])
    # Llama: group by each claimed chain
    llama_by_chain = defaultdict(set)
    llama_ctx = {}  # addr -> row(s)
    for r in llama_rows:
        for ch in r["target_chains"]:
            llama_by_chain[ch].add(r["address"])
        llama_ctx.setdefault(r["address"], []).append(r)

    creation = {}  # "chain:addr" -> creation
    for ch, cid in [(c, CHAINS[c]["id"]) for c in CHAINS]:
        addrs = list(dict.fromkeys(gt_by_chain.get(ch, []) + list(llama_by_chain.get(ch, set()))))
        if not addrs:
            continue
        cr = get_creation(cid, addrs)
        for a, info in cr.items():
            creation[f"{ch}:{a}"] = info
        print(f"  creation {ch}: {len(cr)}/{len(addrs)} exist", file=sys.stderr)

    # ---- build task list of existing (chain,addr) ----
    tasks = []
    gt_ctx = {f"{d['chain']}:{d['address']}": d for d in gt_rows}
    for key, info in creation.items():
        ch, addr = key.split(":")
        src = "gt" if key in gt_ctx else "llama"
        tasks.append((ch, addr, src, info))

    print(f"total existing contracts to enrich: {len(tasks)}", file=sys.stderr)

    done = 0
    for ch, addr, src, info in tasks:
        key = f"{ch}:{addr}"
        if key in enriched and enriched[key].get("_complete"):
            continue
        cid = CHAINS[ch]["id"]
        c = CHAINS[ch]
        # source
        j = es(cid, {"module": "contract", "action": "getsourcecode", "address": addr})
        feats = {}
        if j and j.get("status") == "1" and isinstance(j.get("result"), list) and j["result"]:
            feats = classify_source(j["result"][0])
            # proxy hop
            if feats.get("proxy") and feats.get("impl"):
                ji = es(cid, {"module": "contract", "action": "getsourcecode", "address": feats["impl"]})
                if ji and ji.get("status") == "1" and ji["result"]:
                    impl_feats = classify_source(ji["result"][0])
                    feats["impl_name"] = impl_feats.get("name")
                    feats["impl_verified"] = impl_feats.get("verified")
                    # merge logic signal from implementation
                    feats["custom_verbs"] = sorted(set(feats.get("custom_verbs", [])) | set(impl_feats.get("custom_verbs", [])))
                    feats["nonstd_funcs"] = sorted(set(feats.get("nonstd_funcs", [])) | set(impl_feats.get("nonstd_funcs", [])))[:40]
                    if impl_feats.get("src_hash"):
                        feats["src_hash"] = impl_feats["src_hash"]
                    feats["is_bare"] = impl_feats.get("is_bare")
        # balances
        nat = native_balance(cid, addr)
        wn = token_balance(cid, c["wnative"], addr)
        st = token_balance(cid, c["stable"], addr)
        st2 = token_balance(cid, c["stable2"], addr)
        own = 0
        if src == "gt":
            own = token_balance(cid, addr, addr)  # contract holding its own token
        rec = {
            "chain": ch, "address": addr, "source": src,
            "creation": info,
            "feats": feats,
            "bal": {"native_wei": str(nat), "wnative": str(wn),
                    "stable": str(st), "stable2": str(st2), "own": str(own)},
            "native_price": nprice.get(ch),
            "_complete": True,
        }
        if src == "gt":
            rec["gt"] = gt_ctx.get(key)
        else:
            rec["llama"] = llama_ctx.get(addr)
        enriched[key] = rec
        done += 1
        if done % 10 == 0:
            json.dump(enriched, open(f"{OUT}/enriched.json", "w"), indent=1)
            print(f"  ...{done} enriched", file=sys.stderr)

    json.dump(enriched, open(f"{OUT}/enriched.json", "w"), indent=1)
    print(f"DONE. enriched {len(enriched)} contracts.")


if __name__ == "__main__":
    main()
