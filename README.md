# DeFi contract-discovery sweep

Defensive **pre-review triage**: find recently-deployed smart contracts across
**BNB Chain, Ethereum, Arbitrum and Base** that (a) are confirmed on-chain to
hold or control real value and (b) run **custom fund-moving logic** of their own
(claim / mint / redeem / stake / reward / interest / settlement / escrow /
bridging / pricing …) rather than only shuffling balances with ordinary token
machinery.

The output is a broad, deliberately inclusive list meant to feed a later
code-reading stage. **Nothing here is audited and inclusion is not a claim of any
flaw.** The candidate list is [`REPORT.md`](./REPORT.md).

## What qualifies / what is excluded

Qualifies: young, hand-rolled contracts that do something custom with money, and
hold something real. Only three things are excluded: contracts holding nothing
(drained / empty / fiction), deliberate self-backdoor rugs (deferred to the
code-reading stage — flagged, not filtered here), and **bare tokens with no
custom logic** (however large). Powerful admins, known-team affiliation and
small size are *not* grounds for exclusion.

## Method

**Discovery**
- DEX side — GeckoTerminal `new_pools` / `trending_pools` per chain: recent
  tokens with live traded liquidity (`discover.py`).
- Protocol side — DefiLlama recently-listed protocols (TVL ≥ $100k, listed
  ≤ ~75d) on the four chains, resolved to their money-holding contracts via the
  public TVL-adapter source (`resolve_llama.py`, one config hop where an adapter
  delegates address config to a URL).

**On-chain enrichment** (routed per chain because the free Etherscan V2 key only
covers Ethereum + Arbitrum):
- Ethereum & Arbitrum — Etherscan V2 (`enrich.py`).
- Base — Blockscout Etherscan-compatible API (`enrich_base.py`).
- BNB Chain — public RPC only; no explorer API was available on the supplied
  keys, so custom logic is inferred from **runtime-bytecode function selectors**
  and holdings from a blue-chip basket (`enrich_bsc.py`, `sel_scan.py`,
  `keccak.py`). These rows are marked UNVERIFIED.
- Unverified contracts on eth/arb/base also get the bytecode-selector scan
  (`enrich_unverified.py`) so bare tokens are dropped and real custom logic is
  confirmed.
- Full token holdings + USD for eth/arb/base via Blockscout v2 (`augment_evm.py`).

**Qualification** (`report.py` → `md.py`)
- *Anti-fiction money*: a contract's **own** token is never counted (circular);
  DEX-pool value counts only when the quote side is a blue-chip asset; protocol
  value uses DefiLlama chain-TVL (on-chain-derived by adapters, and **protocol-
  level** — shared across the protocol's listed contracts). Floor set low.
- *Recency*: contracts deployed within 90 days are the primary list (sorted
  newest-first); genuinely older but resolved contracts — including canonical
  shared infrastructure that adapters merely reference — are kept in a separate
  "older" section. Cross-chain deploy-age inference catches same-address twins.
- *Shared codebase*: factory deployment, minimal-proxy clones, identical
  source/bytecode hashes, and protocol suites are all surfaced — a flaw in a new
  shared codebase repeats across every instance.

## Run

Pure Python 3 standard library + `curl`. Set the explorer keys as env vars:

```bash
export ETHERSCAN_KEY=...      # Etherscan V2 (eth + arb on the free tier)
export BLOCKSCOUT_KEY=...      # optional; Base Blockscout works keyless too
cd discovery
python3 discover.py           # -> data/raw_gt.json, data/raw_llama.json
python3 resolve_llama.py       # -> data/llama_addrs.json
python3 enrich.py              # eth + arb   -> data/enriched.json
python3 enrich_base.py         # base
python3 enrich_bsc.py          # bnb chain
python3 enrich_unverified.py   # bytecode scan for unverified eth/arb/base
python3 augment_evm.py         # full holdings for eth/arb/base
python3 report.py && python3 md.py   # -> data/candidates.json, data/REPORT.md
```

Data outputs live in [`data/`](./data). `DISCOVERY_DATA` overrides the output dir.

## Limitations

One adapter hop and one proxy→implementation hop; no deeper dependency tracing,
no simulation. A candidate is **not** rejected because a current parameter or
external feed makes a path unreachable today — that is the next stage's call with
the code in hand. BNB-Chain logic is bytecode-inferred, not source-verified.
Ages, holdings and prices are snapshots at generation time.
