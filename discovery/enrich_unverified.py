"""For UNVERIFIED eth/arb/base contracts, fetch runtime bytecode and run the
selector scan (same as BSC) to confirm custom logic / correctly flag bare."""
import json, sys, hashlib
from sel_scan import scan_bytecode
from evm import evm_getcode

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")
MINIMAL_PROXY_MARK = "363d3d373d3d3d363d73"


def main():
    e = json.load(open(f"{OUT}/enriched.json"))
    n = 0
    for key, rec in e.items():
        ch = rec["chain"]
        f = rec.get("feats", {})
        if ch not in ("ethereum", "arbitrum", "base"):
            continue
        if f.get("verified"):
            continue
        if f.get("_bytecode_scanned"):
            continue
        code = evm_getcode(ch, rec["address"])
        if not code or code == "0x":
            f["_bytecode_scanned"] = True
            continue
        raw = code[2:] if code.startswith("0x") else code
        clone_impl = None
        raw_scan = raw
        if MINIMAL_PROXY_MARK in raw:
            idx = raw.find(MINIMAL_PROXY_MARK) + len(MINIMAL_PROXY_MARK)
            clone_impl = "0x" + raw[idx:idx + 40]
            impl_code = evm_getcode(ch, clone_impl)
            if impl_code and impl_code != "0x":
                raw_scan = impl_code[2:]
        groups = scan_bytecode(raw_scan)
        f["selector_groups"] = groups
        f["custom_verbs"] = sorted(set(f.get("custom_verbs", [])) | set(groups.keys()))
        f["code_hash"] = hashlib.sha256(raw_scan.encode()).hexdigest()[:16]
        if clone_impl:
            f["proxy"] = True
            f["impl"] = clone_impl
            rec.setdefault("creation", {})["clone_impl"] = clone_impl
        # bare decision for unverified: nothing custom AND long code AND not a proxy stub
        short = len(raw) < 400
        if groups or clone_impl or short:
            f["is_bare"] = False if (groups or clone_impl) else None
            if short and not groups and not clone_impl:
                f["proxy_or_minimal"] = True
                f["is_bare"] = False
        else:
            f["is_bare"] = True
        f["_bytecode_scanned"] = True
        n += 1
    json.dump(e, open(f"{OUT}/enriched.json", "w"), indent=1)
    print(f"bytecode-scanned {n} unverified eth/arb/base contracts")


if __name__ == "__main__":
    main()
