"""Add full token-holdings (Blockscout v2) + USD to eth/arb/base records."""
import json, sys
from lib import CHAINS, gt
from evm import bs_token_balances

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")
HOSTS = {"ethereum", "arbitrum", "base"}


def native_price(chain):
    c = CHAINS[chain]
    j = gt(f"simple/networks/{c['gt']}/token_price/{c['wnative']}")
    try:
        return float(list(j["data"]["attributes"]["token_prices"].values())[0])
    except Exception:
        return None


def main():
    enriched = json.load(open(f"{OUT}/enriched.json"))
    nprice = {ch: native_price(ch) for ch in HOSTS}
    print("native prices:", nprice, file=sys.stderr)
    done = 0
    for key, rec in enriched.items():
        ch = rec["chain"]
        if ch not in HOSTS:
            continue
        if rec.get("_holdings_done"):
            continue
        addr = rec["address"]
        toks = bs_token_balances(ch, addr)
        erc20 = [t for t in toks if (t.get("type") or "").upper().startswith("ERC-20")]
        nfts = [t for t in toks if not (t.get("type") or "").upper().startswith("ERC-20")]
        own = addr.lower()
        holdings_usd = sum(t["usd"] for t in erc20 if t.get("usd") and t["addr"] != own)
        own_usd = sum(t["usd"] for t in erc20 if t.get("usd") and t["addr"] == own)
        top = sorted([t for t in erc20 if t.get("usd")], key=lambda t: t["usd"], reverse=True)[:8]
        nat = int(rec["bal"].get("native_wei", "0")) / 1e18
        np = nprice.get(ch)
        native_usd = nat * np if np else None
        rec["native_price"] = np
        rec["holdings"] = {
            "top": [{"sym": t["sym"], "amt": round(t["amt"], 4), "usd": round(t["usd"])} for t in top],
            "holdings_usd": round(holdings_usd),
            "own_usd": round(own_usd),
            "native_amt": round(nat, 5),
            "native_usd": round(native_usd) if native_usd is not None else None,
            "n_erc20": len(erc20), "n_nft_positions": len(nfts),
            "nft_syms": sorted({t["sym"] for t in nfts if t.get("sym")})[:6],
        }
        rec["_holdings_done"] = True
        done += 1
        if done % 15 == 0:
            json.dump(enriched, open(f"{OUT}/enriched.json", "w"), indent=1)
            print(f"  ...{done}", file=sys.stderr)
    json.dump(enriched, open(f"{OUT}/enriched.json", "w"), indent=1)
    print(f"augmented holdings for {done} eth/arb/base records")


if __name__ == "__main__":
    main()
