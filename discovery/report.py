"""Stage 3: qualify enriched contracts and emit the candidate list.

Include/exclude rules (deliberately inclusive; the later code-reading stage
decides promise/exploitability):
  EXCLUDE only:
    - bare token, no custom logic (is_bare and not llama-protocol)
    - holds/controls nothing real anywhere (empty / drained / fiction)
  KEEP everything else (custom money logic + real value), favouring young.

Anti-fiction money rule: never count a contract's OWN token as "real"
(circular); count DEX pool value only when the quote side is a blue-chip
asset; use DefiLlama chain-TVL (on-chain-derived) for protocols.
"""
import json, sys
from collections import defaultdict
from lib import CHAINS, MAJORS, days_since_ts, gt

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")
FLOOR = 25000.0  # low floor; report exact numbers regardless

CHAIN_LABEL = {"ethereum": "Ethereum", "bsc": "BNB Chain", "arbitrum": "Arbitrum", "base": "Base"}


RECENT_DAYS = 90.0        # hard cap: "recently deployed" window
PROXY_RECENT_DAYS = 60.0  # when only a proxy age (pool/listing) is available


def usd(n):
    if n is None:
        return "?"
    n = float(n)
    if abs(n) >= 1e6:
        return f"${n/1e6:.2f}M"
    if abs(n) >= 1e3:
        return f"${n/1e3:.0f}k"
    return f"${n:.0f}"


def fmt_amt(x):
    if x >= 1:
        return f"{x:,.2f}"
    return f"{x:.4g}"


def bsc_extra_prices():
    out = {"bnb": None, "btc": None}
    j = gt("simple/networks/bsc/token_price/0xbb4cdb9cbd36b01bd1cbaebf2de08d9173bc095c")
    try:
        out["bnb"] = float(list(j["data"]["attributes"]["token_prices"].values())[0])
    except Exception:
        pass
    j = gt("simple/networks/bsc/token_price/0x7130d2a12b9bcbfae4f2634d864a1ee1ce3ead9c")
    try:
        out["btc"] = float(list(j["data"]["attributes"]["token_prices"].values())[0])
    except Exception:
        pass
    return out


def age_of(rec):
    """(age_days, source_label)."""
    cr = rec.get("creation") or {}
    ts = cr.get("ts")
    if ts and str(ts) not in ("None", "0"):
        d = days_since_ts(ts)
        if d is not None:
            return d, "deploy"
    # proxies
    if rec.get("source") == "gt" and rec.get("gt"):
        a = rec["gt"].get("age_days")
        if a is not None:
            return a, "pool"
    if rec.get("source") == "llama" and rec.get("llama"):
        a = rec["llama"][0].get("listed_age_days")
        if a is not None:
            return a, "listing"
    return None, "?"


def money(rec, bscp):
    """Return (real_usd, own_note, holds_str, extra_flags)."""
    ch = rec["chain"]
    bal = rec.get("bal", {})
    parts = []
    real = 0.0
    own_note = ""
    if ch in ("ethereum", "arbitrum", "base") and rec.get("holdings"):
        h = rec["holdings"]
        real = (h.get("holdings_usd") or 0) + (h.get("native_usd") or 0)
        toks = [f"{t['sym']} ({usd(t['usd'])})" for t in h.get("top", [])[:4]]
        if h.get("native_usd"):
            toks.insert(0, f"{fmt_amt(h['native_amt'])} native ({usd(h['native_usd'])})")
        if toks:
            parts.append("holds " + ", ".join(toks))
        if h.get("n_nft_positions"):
            parts.append(f"{h['n_nft_positions']} NFT/LP positions ({','.join(h.get('nft_syms',[]))})")
        if h.get("own_usd"):
            own_note = f"+own-token {usd(h['own_usd'])}"
    elif ch == "bsc":
        nat = int(bal.get("native_wei", "0")) / 1e18
        wn = int(bal.get("wnative", "0")) / 1e18
        usdt = int(bal.get("stable", "0")) / 1e18
        usdc = int(bal.get("stable2", "0")) / 1e18
        busd = int(bal.get("busd", "0")) / 1e18
        btcb = int(bal.get("btcb", "0")) / 1e18
        bnbp = bscp.get("bnb") or 0
        btcp = bscp.get("btc") or 0
        real = nat * bnbp + wn * bnbp + usdt + usdc + busd + btcb * btcp
        seg = []
        if nat * bnbp > 500:
            seg.append(f"{nat:.3g} BNB ({usd(nat*bnbp)})")
        if wn * bnbp > 500:
            seg.append(f"{wn:.3g} WBNB ({usd(wn*bnbp)})")
        if usdt > 500:
            seg.append(f"{usd(usdt)} USDT")
        if usdc > 500:
            seg.append(f"{usd(usdc)} USDC")
        if busd > 500:
            seg.append(f"{usd(busd)} BUSD")
        if btcb * btcp > 500:
            seg.append(f"{btcb:.4g} BTCB ({usd(btcb*btcp)})")
        if seg:
            parts.append("holds " + ", ".join(seg))
        own = int(bal.get("own", "0"))
        if own > 0:
            own_note = "holds own token"
    # DEX pool (GT tokens) — only real if quote is a major asset
    pool_real = 0.0
    if rec.get("source") == "gt" and rec.get("gt"):
        g = rec["gt"]
        if g.get("best_quote_major") and g.get("max_reserve"):
            pool_real = g["max_reserve"] / 2.0  # conservative: quote side
            parts.append(f"pool ~{usd(g['max_reserve'])} tot (quote {g.get('best_quote_sym')})")
        elif g.get("max_reserve"):
            parts.append(f"pool ~{usd(g['max_reserve'])} (quote not blue-chip; discounted)")
    # DefiLlama TVL (protocols) — on-chain-derived
    tvl_real = 0.0
    if rec.get("source") == "llama" and rec.get("llama"):
        row = rec["llama"][0]
        tvl_chain = (row.get("target_chains") or {}).get(ch)
        if tvl_chain:
            tvl_real = tvl_chain
            parts.append(f"DefiLlama TVL ~{usd(tvl_chain)} on {CHAIN_LABEL[ch]}")
    real_final = max(real, pool_real, tvl_real)
    holds_str = "; ".join(parts) if parts else "nothing detected"
    if own_note:
        holds_str += f" [{own_note}]"
    return real_final, holds_str


def logic_line(rec):
    ch = rec["chain"]
    f = rec.get("feats", {})
    if rec.get("source") == "llama" and rec.get("llama"):
        row = rec["llama"][0]
        base = f"{row['category']} — part of protocol '{row['protocol']}'"
        nm = f.get("name") or f.get("impl_name")
        if nm:
            base += f" (contract: {nm})"
        return base
    if not f.get("verified"):
        groups = f.get("selector_groups") or {}
        if groups:
            tag = "" if ch == "bsc" else " (unverified; from bytecode)"
            return "exposes " + "; ".join(f"{g} [{','.join(s.split('(')[0] for s in sigs[:3])}]" for g, sigs in groups.items()) + tag
        if f.get("proxy_or_minimal") or f.get("impl"):
            return f"unverified proxy/minimal stub — logic in implementation {(f.get('impl') or '')[:12]}"
        return "unverified — no distinct custom selectors in bytecode (verify source)"
    # eth/arb/base verified
    verbs = [v for v in f.get("custom_verbs", []) if v not in ("issue", "supply", "convert", "wrap")]
    nm = f.get("name") or "?"
    ns = f.get("nonstd_funcs", [])
    hi = [x for x in ns if any(k in x for k in ("claim", "redeem", "stake", "mint", "deposit",
          "withdraw", "reward", "borrow", "vault", "settle", "swap", "distribut", "rebase",
          "harvest", "bridge", "lock", "vest", "buy", "sell"))][:6]
    if not f.get("verified"):
        return f"unverified — custom logic unconfirmed (name {nm})"
    seg = f"custom fund logic ({nm})"
    if verbs:
        seg += ": " + ", ".join(verbs[:6])
    if hi:
        seg += " | fns: " + ", ".join(hi)
    return seg


def main():
    enriched = json.load(open(f"{OUT}/enriched.json"))
    bscp = bsc_extra_prices()
    print("bsc prices:", bscp, file=sys.stderr)

    # codebase groups
    srchash = defaultdict(list)
    codehash = defaultdict(list)
    for k, r in enriched.items():
        f = r.get("feats", {})
        if f.get("src_hash"):
            srchash[f["src_hash"]].append(k)
        if f.get("code_hash"):
            codehash[f["code_hash"]].append(k)

    # cross-chain minimum *deploy* age per address (an old twin on any chain
    # reveals that a same-address contract is not recently deployed — catches
    # canonical infra referenced by adapters and BSC clones with no local age).
    deploy_age = {}
    for r in enriched.values():
        cr = r.get("creation") or {}
        ts = cr.get("ts")
        if ts and str(ts) not in ("None", "0"):
            dd = days_since_ts(ts)
            if dd is not None:
                a = r["address"]
                deploy_age[a] = min(deploy_age.get(a, 1e9), dd)

    cands, older, excluded = [], [], []
    for key, rec in enriched.items():
        ch = rec["chain"]
        f = rec.get("feats", {})
        age, agesrc = age_of(rec)
        real, holds = money(rec, bscp)
        is_llama = rec.get("source") == "llama"
        is_bare = f.get("is_bare") is True

        # shared codebase
        shared = []
        cr = rec.get("creation") or {}
        if cr.get("factory"):
            shared.append(f"factory-deployed ({cr['factory'][:10]}…)")
        if cr.get("clone_impl"):
            shared.append(f"minimal-proxy clone → {cr['clone_impl'][:10]}…")
        if f.get("proxy") and f.get("impl") and not cr.get("clone_impl"):
            shared.append(f"proxy → impl {f['impl'][:10]}…")
        if f.get("src_hash") and len(srchash[f["src_hash"]]) > 1:
            shared.append(f"identical source to {len(srchash[f['src_hash']])-1} other candidate(s)")
        if f.get("code_hash") and len(codehash[f["code_hash"]]) > 1:
            shared.append(f"identical bytecode to {len(codehash[f['code_hash']])-1} other candidate(s)")
        if is_llama:
            prot = rec["llama"][0]["protocol"]
            n_same = sum(1 for r in enriched.values() if r.get("source") == "llama" and r.get("llama") and r["llama"][0]["protocol"] == prot)
            if n_same > 1:
                shared.append(f"1 of {n_same} contracts in protocol suite '{prot}'")
        shared_str = "; ".join(shared) if shared else "no (stand-alone / hand-rolled)"

        rowout = {
            "chain": ch, "chain_label": CHAIN_LABEL[ch], "address": rec["address"],
            "age_days": round(age, 1) if age is not None else None, "age_src": agesrc,
            "real_usd": round(real), "holds": holds, "logic": logic_line(rec),
            "shared": shared_str,
            "provenance": (f"DefiLlama:{rec['llama'][0]['protocol']}" if is_llama else f"DEX pool:{(rec.get('gt') or {}).get('symbol','?')}"),
            "verified": bool(f.get("verified")), "name": f.get("name"),
            "src_hash": f.get("src_hash"), "code_hash": f.get("code_hash"),
            "protocol": (rec["llama"][0]["protocol"] if is_llama else None),
        }

        # ---- exclusion logic ----
        if is_bare and not is_llama:
            excluded.append((rowout, "bare token, no custom logic"))
            continue
        if is_bare and is_llama:
            excluded.append((rowout, "resolved addr is a plain token (protocol's own token)"))
            continue
        if real < 5000 and not (is_llama and (rec['llama'][0].get('target_chains') or {}).get(ch, 0) >= 50000):
            # nothing real held/controlled anywhere
            excluded.append((rowout, f"no real value detected (~{usd(real)}) — empty/drained/fiction"))
            continue

        # ---- recency split (task favours last-couple-weeks / recently deployed) ----
        own_age = age if agesrc == "deploy" else None      # accurate age for THIS instance
        cross_min = deploy_age.get(rowout["address"])       # min deploy age across chains
        if own_age is not None:
            eff = own_age                                   # trust this chain's own deploy age
        elif cross_min is not None:
            eff = cross_min                                 # no local age (e.g. BSC): use a twin's
        else:
            eff = None
        rowout["deploy_age_min"] = round(own_age, 1) if own_age is not None else (
            round(cross_min, 1) if cross_min is not None else None)
        if eff is not None:
            recent = eff <= RECENT_DAYS
        else:
            recent = (age is not None and age <= PROXY_RECENT_DAYS)
        if recent:
            cands.append(rowout)
        else:
            older.append(rowout)

    # rank: within chain by recency then value
    cands.sort(key=lambda r: (r["chain"], r["age_days"] if r["age_days"] is not None else 999))
    older.sort(key=lambda r: (r["deploy_age_min"] if r["deploy_age_min"] is not None else 9e9))
    json.dump({"candidates": cands, "older": older,
               "excluded": [{"row": e[0], "reason": e[1]} for e in excluded]},
              open(f"{OUT}/candidates.json", "w"), indent=1)
    by = defaultdict(int)
    for c in cands:
        by[c["chain_label"]] += 1
    print(f"CANDIDATES (<= {RECENT_DAYS:.0f}d): {len(cands)}  OLDER(resolved): {len(older)}  EXCLUDED: {len(excluded)}")
    print("by chain:", dict(by))


if __name__ == "__main__":
    main()
