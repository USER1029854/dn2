"""Source-code classification shared by Etherscan (eth/arb) and Blockscout (base)."""
import json, hashlib, re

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
                "lock", "swap", "flash", "rollover", "leverage", "principal",
                "coupon", "maturity", "supply", "issue", "convert", "wrap",
                "peg", "oracle", "nav", "dividend", "reflect"]

# verbs that are "weak" on their own (common in plain wrappers/imports)
WEAK = {"lock", "unlock", "swap", "supply", "issue", "wrap", "convert",
        "vault", "oracle", "peg"}


def _full_source(js):
    src = js.get("SourceCode") or ""
    add = js.get("AdditionalSources")
    if isinstance(add, list):
        for a in add:
            src += "\n" + (a.get("SourceCode") or "")
    return src


def classify_source(js):
    src = _full_source(js)
    abi = js.get("ABI") or ""
    name = js.get("ContractName") or ""
    proxy = (js.get("Proxy") == "1") or (js.get("IsProxy") is True) or \
            (str(js.get("IsProxy")).lower() == "true")
    impl = (js.get("Implementation") or js.get("ImplementationAddress") or "")
    if not impl:
        impls = js.get("ImplementationAddresses")
        if isinstance(impls, list) and impls:
            impl = impls[0] if isinstance(impls[0], str) else (impls[0].get("Address") or impls[0].get("address") or "")
    impl = (impl or "").lower() or None
    verified = bool(abi) and abi != "Contract source code not verified" and abi != "[]"
    feats = {"verified": verified, "name": name, "proxy": bool(proxy),
             "impl": impl, "compiler": js.get("CompilerVersion"),
             "custom_verbs": [], "nonstd_funcs": [], "is_bare": None,
             "src_hash": None, "src_len": len(src)}
    if not verified:
        return feats
    funcs = []
    try:
        for item in json.loads(abi):
            if item.get("type") == "function" and item.get("name"):
                funcs.append(item["name"].lower())
    except Exception:
        pass
    nonstd = sorted(set(f for f in funcs if f not in STD_ERC20))
    low = src.lower()
    verbs = sorted({v for v in CUSTOM_VERBS if v in low})
    feats["nonstd_funcs"] = nonstd[:40]
    feats["custom_verbs"] = verbs
    feats["src_hash"] = hashlib.sha256(re.sub(r"\s+", "", src).encode()).hexdigest()[:16]
    looks_token = ("transfer" in low and ("totalsupply" in low or "decimals" in low))
    strong_custom = bool(set(verbs) - WEAK)
    feats["is_bare"] = bool(looks_token and not nonstd and not strong_custom)
    return feats
