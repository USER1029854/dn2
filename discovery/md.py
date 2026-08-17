"""Render candidates.json -> REPORT.md (the deliverable)."""
import json
from collections import defaultdict
from datetime import datetime, timezone

import os as _os
OUT = _os.environ.get("DISCOVERY_DATA") or _os.path.join(
    _os.path.dirname(_os.path.abspath(__file__)), "..", "data")


def fmt_usd(n):
    n = float(n or 0)
    if n >= 1e6:
        return f"${n/1e6:.2f}M"
    if n >= 1e3:
        return f"${n/1e3:.0f}k"
    return f"${n:.0f}"


d = json.load(open(f"{OUT}/candidates.json"))
cands = d["candidates"]
excluded = d["excluded"]

CHAIN_ORDER = ["BNB Chain", "Ethereum", "Arbitrum", "Base"]
EXPLORER = {"BNB Chain": "https://bscscan.com/address/",
            "Ethereum": "https://etherscan.io/address/",
            "Arbitrum": "https://arbiscan.io/address/",
            "Base": "https://basescan.org/address/"}

by_chain = defaultdict(list)
for c in cands:
    by_chain[c["chain_label"]].append(c)

L = []
today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
L.append(f"# DeFi contract-discovery sweep — candidate list\n")
L.append(f"_Generated {today} · defensive pre-review triage · "
         f"{len(cands)} candidates across BNB Chain, Ethereum, Arbitrum, Base._\n")
L.append("**What this is.** A broad, deliberately inclusive list of recently-deployed "
         "contracts that (a) were confirmed on-chain to hold or control real value and "
         "(b) run custom fund-moving logic of their own. It is triage input for a later "
         "code-reading stage — nothing here is audited, and inclusion is not a claim of "
         "any flaw. Ages, holdings and logic are as observed at generation time.\n")
L.append("**Money is confirmed on-chain, anti-fiction:** a contract's *own* token is never "
         "counted as value (circular); DEX-pool value counts only when the quote side is a "
         "blue-chip asset (WETH/WBNB/USDC/USDT/…); protocol value uses DefiLlama chain-TVL, "
         "which is derived from on-chain balances by public adapters. Floor set low on "
         "purpose — sums are reported so the next stage can prioritise.\n")

for chain in CHAIN_ORDER:
    rows = by_chain.get(chain, [])
    if not rows:
        continue
    base = EXPLORER[chain]
    L.append(f"\n## {chain} — {len(rows)} candidates\n")
    for i, c in enumerate(rows, 1):
        age = f"{c['age_days']}d ({c['age_src']})" if c["age_days"] is not None else "?"
        ver = "verified" if c["verified"] else "UNVERIFIED"
        L.append(f"**{i}. `{c['address']}`**  ·  {age}  ·  {ver}  ·  {c['provenance']}  \n"
                 f"[{base}{c['address']}]({base}{c['address']})  \n"
                 f"- **Holds (real, on-chain):** {c['holds']}  →  ≈**{fmt_usd(c['real_usd'])}**\n"
                 f"- **Custom logic:** {c['logic']}\n"
                 f"- **Shared codebase:** {c['shared']}\n")

# shared-codebase families
fam = defaultdict(list)
for c in cands:
    if c.get("src_hash"):
        fam[("src", c["src_hash"])].append(c)
    if c.get("code_hash"):
        fam[("code", c["code_hash"])].append(c)
protfam = defaultdict(list)
for c in cands:
    if c.get("protocol"):
        protfam[c["protocol"]].append(c)
mult = {k: v for k, v in fam.items() if len(v) > 1}
multp = {k: v for k, v in protfam.items() if len(v) > 1}
if mult or multp:
    L.append("\n## Shared-codebase families (a flaw here repeats across every instance)\n")
    for (kind, h), v in mult.items():
        tag = "identical source" if kind == "src" else "identical bytecode"
        L.append(f"- **{tag}** ({h}): " + ", ".join(f"`{x['address'][:10]}…`({x['chain_label']})" for x in v))
    for p, v in multp.items():
        L.append(f"- **Protocol suite '{p}'**: {len(v)} contracts — "
                 + ", ".join(f"`{x['address'][:10]}…`({x['chain_label']})" for x in v))

# older-but-resolved contracts (outside the recency window)
older = d.get("older", [])
if older:
    L.append("\n## Older resolved contracts (>90d — outside the recency window, listed for completeness)\n")
    L.append("These carry real value and custom logic but are **not recently deployed** "
             "(often a protocol's older core, or canonical shared infrastructure such as "
             "Uniswap position managers that adapters merely reference). De-prioritised vs the "
             "list above.\n")
    for c in older:
        da = f"{c['deploy_age_min']}d" if c.get("deploy_age_min") is not None else f"{c['age_days']}d ({c['age_src']})"
        L.append(f"- **{c['chain_label']}** `{c['address']}` · {da} · {c['provenance']} · "
                 f"holds ≈{fmt_usd(c['real_usd'])} · {c['logic']}")

# appendix: recent protocols with confirmed TVL but address not auto-resolved
try:
    raw_llama = json.load(open(f"{OUT}/raw_llama.json"))
except Exception:
    raw_llama = []
resolved_names = {c.get("protocol") for c in cands if c.get("protocol")}
CH_LABEL = {"ethereum": "Ethereum", "bsc": "BNB Chain", "arbitrum": "Arbitrum", "base": "Base"}
unresolved = []
for p in raw_llama:
    if p["name"] in resolved_names:
        continue
    chs = ", ".join(CH_LABEL[c] for c in p.get("chains", []) if c in CH_LABEL)
    if not chs:
        continue
    unresolved.append(p)
if unresolved:
    L.append("\n## Recent protocols with confirmed TVL — address not auto-resolved (resolve manually next)\n")
    L.append("Real, recently-listed protocols on the target chains whose money-holding "
             "contracts my automated adapter pass could not pin to an address (dynamic "
             "config / factory-enumerated / on-chain registry). Listed so the sweep stays "
             "broad — each is worth a manual address resolution.\n")
    for p in sorted(unresolved, key=lambda x: x.get("listed_age_days", 999)):
        chs = ", ".join(CH_LABEL[c] for c in p.get("chains", []) if c in CH_LABEL)
        L.append(f"- **{p['name']}** — {p.get('category')} · {chs} · TVL ~{fmt_usd(p.get('tvl'))} · "
                 f"listed {p.get('listed_age_days')}d ago · DefiLlama slug `{p.get('slug')}`")

# excluded summary
byr = defaultdict(int)
for e in excluded:
    r = e["reason"].split("(")[0].split("—")[0].strip()
    byr[r] += 1
L.append("\n## Excluded (transparency — the bar)\n")
L.append(f"{len(excluded)} enriched contracts were dropped. By reason:\n")
for r, n in sorted(byr.items(), key=lambda x: -x[1]):
    L.append(f"- {n}× {r}")

L.append("\n## Method & limits\n")
L.append("- **Discovery.** DEX side: GeckoTerminal new/trending pools per chain (recent tokens "
         "with live traded liquidity). Protocol side: DefiLlama recently-listed protocols "
         "(TVL ≥ $100k, listed ≤ ~75d) on the four chains, resolved to money-holding contracts "
         "via their public TVL-adapter source (one config hop where the adapter delegates).")
L.append("- **On-chain enrichment.** Ethereum & Arbitrum via Etherscan V2; **Base via Blockscout** "
         "(the free Etherscan V2 key does not cover Base or BNB Chain); **BNB Chain via public RPC "
         "only** — no explorer API was available on the supplied keys, so BNB-Chain custom logic is "
         "inferred from **runtime-bytecode function selectors** and holdings from a blue-chip basket, "
         "not verified source. Those rows are marked UNVERIFIED and are the right shape for the "
         "code-reading stage to confirm.")
L.append("- **Age** is deploy time where the explorer gives it; otherwise a clearly-labelled proxy "
         "(first-pool time for tokens, DefiLlama listing time for protocols).")
L.append("- **Depth.** One adapter hop and one proxy→implementation hop; no dependency tracing "
         "beyond that, no simulation. A candidate is **not** rejected because a current parameter or "
         "external feed makes a path unreachable today — that is the next stage's call with code in hand.")
L.append("- **Not filtered here:** deliberate self-backdoor 'rug' intent (needs the code read) and "
         "clean-template maturity are left for the next stage; flagged, not excluded. Powerful admins, "
         "known-team affiliation, and small size are deliberately **not** grounds for exclusion.")

with open(f"{OUT}/REPORT.md", "w") as fh:
    fh.write("\n".join(L) + "\n")
print("wrote REPORT.md")
