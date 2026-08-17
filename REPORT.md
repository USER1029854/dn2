# DeFi contract-discovery sweep — candidate list

_Generated 2026-08-17 · defensive pre-review triage · 25 candidates across BNB Chain, Ethereum, Arbitrum, Base._

**What this is.** A broad, deliberately inclusive list of recently-deployed contracts that (a) were confirmed on-chain to hold or control real value and (b) run custom fund-moving logic of their own. It is triage input for a later code-reading stage — nothing here is audited, and inclusion is not a claim of any flaw. Ages, holdings and logic are as observed at generation time.

**Money is confirmed on-chain, anti-fiction:** a contract's *own* token is never counted as value (circular); DEX-pool value counts only when the quote side is a blue-chip asset (WETH/WBNB/USDC/USDT/…); protocol value uses DefiLlama chain-TVL, which is derived from on-chain balances by public adapters. Floor set low on purpose — sums are reported so the next stage can prioritise.


## BNB Chain — 3 candidates

**1. `0x420a001c9b04d9feb68d4f251bedb76cbc8bffff`**  ·  0.0d (pool)  ·  UNVERIFIED  ·  DEX pool:BEHEMOTH  
[https://bscscan.com/address/0x420a001c9b04d9feb68d4f251bedb76cbc8bffff](https://bscscan.com/address/0x420a001c9b04d9feb68d4f251bedb76cbc8bffff)  
- **Holds (real, on-chain):** pool ~$217k tot (quote WBNB) [holds own token]  →  ≈**$108k**
- **Custom logic:** exposes staking/reward [withdraw]
- **Shared codebase:** no (stand-alone / hand-rolled)

**2. `0x7a4a5c919ae2541aed11041a1aeee68f1287f95b`**  ·  45.0d (listing)  ·  UNVERIFIED  ·  DefiLlama:UNCX Network V4  
[https://bscscan.com/address/0x7a4a5c919ae2541aed11041a1aeee68f1287f95b](https://bscscan.com/address/0x7a4a5c919ae2541aed11041a1aeee68f1287f95b)  
- **Holds (real, on-chain):** DefiLlama TVL ~$24k on BNB Chain  →  ≈**$24k**
- **Custom logic:** Token Locker — part of protocol 'UNCX Network V4' (contract: UNI-V4-POSM)
- **Shared codebase:** 1 of 26 contracts in protocol suite 'UNCX Network V4'

**3. `0xd8c5bb7137021d93e70b7814c697bed303573b21`**  ·  45.0d (listing)  ·  UNVERIFIED  ·  DefiLlama:UNCX Network V4  
[https://bscscan.com/address/0xd8c5bb7137021d93e70b7814c697bed303573b21](https://bscscan.com/address/0xd8c5bb7137021d93e70b7814c697bed303573b21)  
- **Holds (real, on-chain):** DefiLlama TVL ~$24k on BNB Chain  →  ≈**$24k**
- **Custom logic:** Token Locker — part of protocol 'UNCX Network V4' (contract: UNCX-V4-LOCK)
- **Shared codebase:** 1 of 26 contracts in protocol suite 'UNCX Network V4'


## Ethereum — 9 candidates

**1. `0x3cdb41027d61c413e064e84d9c21812b6ef004f1`**  ·  7.6d (deploy)  ·  verified  ·  DEX pool:Prometheus  
[https://etherscan.io/address/0x3cdb41027d61c413e064e84d9c21812b6ef004f1](https://etherscan.io/address/0x3cdb41027d61c413e064e84d9c21812b6ef004f1)  
- **Holds (real, on-chain):** holds 0.0511 native ($97); pool ~$26k tot (quote WETH)  →  ≈**$13k**
- **Custom logic:** custom fund logic (Prometheus): lock, swap | fns: _maxtaxswap, _taxswapthreshold, manualswap
- **Shared codebase:** no (stand-alone / hand-rolled)

**2. `0xb7da7b8ffca7ca4bff6b68024d4ba50ef337d049`**  ·  17.7d (deploy)  ·  verified  ·  DefiLlama:Enhanced  
[https://etherscan.io/address/0xb7da7b8ffca7ca4bff6b68024d4ba50ef337d049](https://etherscan.io/address/0xb7da7b8ffca7ca4bff6b68024d4ba50ef337d049)  
- **Holds (real, on-chain):** holds PAXG ($794), USDC ($0); DefiLlama TVL ~$149k on Ethereum  →  ≈**$149k**
- **Custom logic:** Yield — part of protocol 'Enhanced' (contract: ERC1967Proxy)
- **Shared codebase:** proxy → impl 0xa023c751…

**3. `0xd88f38f930b7952f2db2432cb002e7abbf3dd869`**  ·  63.2d (deploy)  ·  verified  ·  DefiLlama:UNCX Network V4  
[https://etherscan.io/address/0xd88f38f930b7952f2db2432cb002e7abbf3dd869](https://etherscan.io/address/0xd88f38f930b7952f2db2432cb002e7abbf3dd869)  
- **Holds (real, on-chain):** holds HEX ($0); DefiLlama TVL ~$1.38M on Ethereum  →  ≈**$1.38M**
- **Custom logic:** Token Locker — part of protocol 'UNCX Network V4' (contract: PositionManager)
- **Shared codebase:** factory-deployed (0x4e59b448…); identical source to 5 other candidate(s); 1 of 26 contracts in protocol suite 'UNCX Network V4'

**4. `0x8cda03e2004c35e07963fb792c6b7511dabee369`**  ·  66.8d (deploy)  ·  verified  ·  DefiLlama:Vault Street primeUSD  
[https://etherscan.io/address/0x8cda03e2004c35e07963fb792c6b7511dabee369](https://etherscan.io/address/0x8cda03e2004c35e07963fb792c6b7511dabee369)  
- **Holds (real, on-chain):** DefiLlama TVL ~$6.37M on Ethereum  →  ≈**$6.37M**
- **Custom logic:** RWA — part of protocol 'Vault Street primeUSD' (contract: TransparentUpgradeableProxy)
- **Shared codebase:** proxy → impl 0x03e0116b…; 1 of 2 contracts in protocol suite 'Vault Street primeUSD'

**5. `0x7ea76108975ec0998b9bc2db04b4eca986400dd7`**  ·  66.8d (deploy)  ·  verified  ·  DefiLlama:Vault Street primeUSD  
[https://etherscan.io/address/0x7ea76108975ec0998b9bc2db04b4eca986400dd7](https://etherscan.io/address/0x7ea76108975ec0998b9bc2db04b4eca986400dd7)  
- **Holds (real, on-chain):** DefiLlama TVL ~$6.37M on Ethereum  →  ≈**$6.37M**
- **Custom logic:** RWA — part of protocol 'Vault Street primeUSD' (contract: TransparentUpgradeableProxy)
- **Shared codebase:** proxy → impl 0xb0b01a72…; 1 of 2 contracts in protocol suite 'Vault Street primeUSD'

**6. `0xe76c5b78f93909d34404e9eb4c1f19e7582a5de1`**  ·  67.5d (deploy)  ·  verified  ·  DEX pool:H  
[https://etherscan.io/address/0xe76c5b78f93909d34404e9eb4c1f19e7582a5de1](https://etherscan.io/address/0xe76c5b78f93909d34404e9eb4c1f19e7582a5de1)  
- **Holds (real, on-chain):** holds H ($10k); pool ~$1.28M tot (quote USDT)  →  ≈**$639k**
- **Custom logic:** custom fund logic (TransparentUpgradeableProxy): lock
- **Shared codebase:** proxy → impl 0x85d0b85f…

**7. `0x0000000000000adc9a108591e718f2aee963a2a7`**  ·  69.2d (deploy)  ·  verified  ·  DefiLlama:Panoptic V2  
[https://etherscan.io/address/0x0000000000000adc9a108591e718f2aee963a2a7](https://etherscan.io/address/0x0000000000000adc9a108591e718f2aee963a2a7)  
- **Holds (real, on-chain):** DefiLlama TVL ~$1.13M on Ethereum  →  ≈**$1.13M**
- **Custom logic:** Options — part of protocol 'Panoptic V2' (contract: PanopticFactoryV3)
- **Shared codebase:** factory-deployed (0x4844f1c9…); 1 of 2 contracts in protocol suite 'Panoptic V2'

**8. `0x0000000000000c51d0f8cf4bd9ade7191372a625`**  ·  69.2d (deploy)  ·  verified  ·  DefiLlama:Panoptic V2  
[https://etherscan.io/address/0x0000000000000c51d0f8cf4bd9ade7191372a625](https://etherscan.io/address/0x0000000000000c51d0f8cf4bd9ade7191372a625)  
- **Holds (real, on-chain):** DefiLlama TVL ~$1.13M on Ethereum  →  ≈**$1.13M**
- **Custom logic:** Options — part of protocol 'Panoptic V2' (contract: PanopticFactoryV4)
- **Shared codebase:** factory-deployed (0x58e86925…); 1 of 2 contracts in protocol suite 'Panoptic V2'

**9. `0xd0580192e98ea6ceb9c7b6191ed2e27560911697`**  ·  69.3d (deploy)  ·  verified  ·  DefiLlama:Tori Finance  
[https://etherscan.io/address/0xd0580192e98ea6ceb9c7b6191ed2e27560911697](https://etherscan.io/address/0xd0580192e98ea6ceb9c7b6191ed2e27560911697)  
- **Holds (real, on-chain):** DefiLlama TVL ~$64.12M on Ethereum  →  ≈**$64.12M**
- **Custom logic:** Basis Trading — part of protocol 'Tori Finance' (contract: ERC1967Proxy)
- **Shared codebase:** factory-deployed (0x9b35af71…); proxy → impl 0xb1d133fe…


## Arbitrum — 7 candidates

**1. `0x93590f9a18ed444dd90ecbeca094aa9367452472`**  ·  30.1d (deploy)  ·  UNVERIFIED  ·  DefiLlama:AutoRange  
[https://arbiscan.io/address/0x93590f9a18ed444dd90ecbeca094aa9367452472](https://arbiscan.io/address/0x93590f9a18ed444dd90ecbeca094aa9367452472)  
- **Holds (real, on-chain):** DefiLlama TVL ~$99k on Arbitrum  →  ≈**$99k**
- **Custom logic:** Dexs — part of protocol 'AutoRange'
- **Shared codebase:** minimal-proxy clone → 0x0000007f…

**2. `0x0b7b4b6965112a31b202be1537437fb9ccf04776`**  ·  34.8d (deploy)  ·  UNVERIFIED  ·  DefiLlama:T3tris Finance  
[https://arbiscan.io/address/0x0b7b4b6965112a31b202be1537437fb9ccf04776](https://arbiscan.io/address/0x0b7b4b6965112a31b202be1537437fb9ccf04776)  
- **Holds (real, on-chain):** DefiLlama TVL ~$11.35M on Arbitrum  →  ≈**$11.35M**
- **Custom logic:** Onchain Capital Allocator — part of protocol 'T3tris Finance'
- **Shared codebase:** factory-deployed (0xf51de054…); proxy → impl 0x00000000…; identical bytecode to 4 other candidate(s); 1 of 5 contracts in protocol suite 'T3tris Finance'

**3. `0x3134e1ab2cc3487dbb39ce1e24f029469a08bbe3`**  ·  35.4d (deploy)  ·  UNVERIFIED  ·  DefiLlama:T3tris Finance  
[https://arbiscan.io/address/0x3134e1ab2cc3487dbb39ce1e24f029469a08bbe3](https://arbiscan.io/address/0x3134e1ab2cc3487dbb39ce1e24f029469a08bbe3)  
- **Holds (real, on-chain):** DefiLlama TVL ~$11.35M on Arbitrum  →  ≈**$11.35M**
- **Custom logic:** Onchain Capital Allocator — part of protocol 'T3tris Finance'
- **Shared codebase:** factory-deployed (0x6179d108…); proxy → impl 0x00000000…; identical bytecode to 4 other candidate(s); 1 of 5 contracts in protocol suite 'T3tris Finance'

**4. `0x183413d831fec3594e617053d8969fa72d74ba80`**  ·  37.5d (deploy)  ·  UNVERIFIED  ·  DefiLlama:T3tris Finance  
[https://arbiscan.io/address/0x183413d831fec3594e617053d8969fa72d74ba80](https://arbiscan.io/address/0x183413d831fec3594e617053d8969fa72d74ba80)  
- **Holds (real, on-chain):** DefiLlama TVL ~$11.35M on Arbitrum  →  ≈**$11.35M**
- **Custom logic:** Onchain Capital Allocator — part of protocol 'T3tris Finance'
- **Shared codebase:** factory-deployed (0xfa88e9f9…); proxy → impl 0x00000000…; identical bytecode to 4 other candidate(s); 1 of 5 contracts in protocol suite 'T3tris Finance'

**5. `0x91ba525861c16aa8cd4d6974e4058cc846f42ebe`**  ·  38.7d (deploy)  ·  verified  ·  DefiLlama:AZverse Perps  
[https://arbiscan.io/address/0x91ba525861c16aa8cd4d6974e4058cc846f42ebe](https://arbiscan.io/address/0x91ba525861c16aa8cd4d6974e4058cc846f42ebe)  
- **Holds (real, on-chain):** holds USDC ($50k), USDT0 ($48k), USDE ($16); DefiLlama TVL ~$50.39M on Arbitrum  →  ≈**$50.39M**
- **Custom logic:** Derivatives — part of protocol 'AZverse Perps' (contract: ERC1967Proxy)
- **Shared codebase:** proxy → impl 0x94a99081…

**6. `0x271cbb50e0af266bf4a3657e8c5b4b895258d306`**  ·  50.5d (deploy)  ·  UNVERIFIED  ·  DefiLlama:T3tris Finance  
[https://arbiscan.io/address/0x271cbb50e0af266bf4a3657e8c5b4b895258d306](https://arbiscan.io/address/0x271cbb50e0af266bf4a3657e8c5b4b895258d306)  
- **Holds (real, on-chain):** DefiLlama TVL ~$11.35M on Arbitrum  →  ≈**$11.35M**
- **Custom logic:** Onchain Capital Allocator — part of protocol 'T3tris Finance'
- **Shared codebase:** factory-deployed (0xddb2d0cf…); proxy → impl 0x00000000…; identical bytecode to 4 other candidate(s); 1 of 5 contracts in protocol suite 'T3tris Finance'

**7. `0x28490ce3976bffc6a2ff4f5360174aea7e881f71`**  ·  63.7d (deploy)  ·  UNVERIFIED  ·  DefiLlama:T3tris Finance  
[https://arbiscan.io/address/0x28490ce3976bffc6a2ff4f5360174aea7e881f71](https://arbiscan.io/address/0x28490ce3976bffc6a2ff4f5360174aea7e881f71)  
- **Holds (real, on-chain):** DefiLlama TVL ~$11.35M on Arbitrum  →  ≈**$11.35M**
- **Custom logic:** Onchain Capital Allocator — part of protocol 'T3tris Finance'
- **Shared codebase:** factory-deployed (0x0acbe9d0…); proxy → impl 0x00000000…; identical bytecode to 4 other candidate(s); 1 of 5 contracts in protocol suite 'T3tris Finance'


## Base — 6 candidates

**1. `0xf6a70085b7f79fa76b04ebf7a2d7d87c3c5c04bc`**  ·  36.3d (deploy)  ·  verified  ·  DefiLlama:Morpho Midnight  
[https://basescan.org/address/0xf6a70085b7f79fa76b04ebf7a2d7d87c3c5c04bc](https://basescan.org/address/0xf6a70085b7f79fa76b04ebf7a2d7d87c3c5c04bc)  
- **Holds (real, on-chain):** DefiLlama TVL ~$5.93M on Base  →  ≈**$5.93M**
- **Custom logic:** Lending — part of protocol 'Morpho Midnight' (contract: VaultV2)
- **Shared codebase:** factory-deployed (0x45011255…); 1 of 4 contracts in protocol suite 'Morpho Midnight'

**2. `0xe690a58ef52854513462745237f6a213a0d54df1`**  ·  36.3d (deploy)  ·  verified  ·  DefiLlama:Morpho Midnight  
[https://basescan.org/address/0xe690a58ef52854513462745237f6a213a0d54df1](https://basescan.org/address/0xe690a58ef52854513462745237f6a213a0d54df1)  
- **Holds (real, on-chain):** DefiLlama TVL ~$5.93M on Base  →  ≈**$5.93M**
- **Custom logic:** Lending — part of protocol 'Morpho Midnight' (contract: VaultV2)
- **Shared codebase:** factory-deployed (0x45011255…); 1 of 4 contracts in protocol suite 'Morpho Midnight'

**3. `0xfa750dd0099eadb72d401244de73ce7b89edf90f`**  ·  36.3d (deploy)  ·  verified  ·  DefiLlama:Morpho Midnight  
[https://basescan.org/address/0xfa750dd0099eadb72d401244de73ce7b89edf90f](https://basescan.org/address/0xfa750dd0099eadb72d401244de73ce7b89edf90f)  
- **Holds (real, on-chain):** DefiLlama TVL ~$5.93M on Base  →  ≈**$5.93M**
- **Custom logic:** Lending — part of protocol 'Morpho Midnight' (contract: VaultV2)
- **Shared codebase:** factory-deployed (0x45011255…); 1 of 4 contracts in protocol suite 'Morpho Midnight'

**4. `0xadedd8ab6de832766fedf0fac4992e5c4d3ea18a`**  ·  41.4d (deploy)  ·  verified  ·  DefiLlama:Morpho Midnight  
[https://basescan.org/address/0xadedd8ab6de832766fedf0fac4992e5c4d3ea18a](https://basescan.org/address/0xadedd8ab6de832766fedf0fac4992e5c4d3ea18a)  
- **Holds (real, on-chain):** holds CBBTC ($1.99M), WETH ($869k), CBETH ($524k), USDC ($14k); DefiLlama TVL ~$5.93M on Base  →  ≈**$5.93M**
- **Custom logic:** Lending — part of protocol 'Morpho Midnight' (contract: Midnight)
- **Shared codebase:** factory-deployed (0x64f0a91e…); 1 of 4 contracts in protocol suite 'Morpho Midnight'

**5. `0x1a44233fae8d50f1aeb3a5d58dd426ff4814cb53`**  ·  48.3d (deploy)  ·  verified  ·  DEX pool:QUID  
[https://basescan.org/address/0x1a44233fae8d50f1aeb3a5d58dd426ff4814cb53](https://basescan.org/address/0x1a44233fae8d50f1aeb3a5d58dd426ff4814cb53)  
- **Holds (real, on-chain):** pool ~$897k tot (quote USDC)  →  ≈**$448k**
- **Custom logic:** custom fund logic (SquidToken): lock, reflect, swap
- **Shared codebase:** no (stand-alone / hand-rolled)

**6. `0xefdf2e686099bd2a8d6af226652735503deb74f1`**  ·  60.8d (deploy)  ·  verified  ·  DefiLlama:Krystal Community Vault  
[https://basescan.org/address/0xefdf2e686099bd2a8d6af226652735503deb74f1](https://basescan.org/address/0xefdf2e686099bd2a8d6af226652735503deb74f1)  
- **Holds (real, on-chain):** DefiLlama TVL ~$200k on Base  →  ≈**$200k**
- **Custom logic:** Liquidity Manager — part of protocol 'Krystal Community Vault' (contract: SharedVaultFactory)
- **Shared codebase:** factory-deployed (0xba5ed099…)


## Shared-codebase families (a flaw here repeats across every instance)

- **identical bytecode** (c7d1b103cd435b0a): `0x0b7b4b69…`(Arbitrum), `0x3134e1ab…`(Arbitrum), `0x183413d8…`(Arbitrum), `0x271cbb50…`(Arbitrum), `0x28490ce3…`(Arbitrum)
- **Protocol suite 'T3tris Finance'**: 5 contracts — `0x0b7b4b69…`(Arbitrum), `0x3134e1ab…`(Arbitrum), `0x183413d8…`(Arbitrum), `0x271cbb50…`(Arbitrum), `0x28490ce3…`(Arbitrum)
- **Protocol suite 'Morpho Midnight'**: 4 contracts — `0xf6a70085…`(Base), `0xe690a58e…`(Base), `0xfa750dd0…`(Base), `0xadedd8ab…`(Base)
- **Protocol suite 'UNCX Network V4'**: 3 contracts — `0x7a4a5c91…`(BNB Chain), `0xd8c5bb71…`(BNB Chain), `0xd88f38f9…`(Ethereum)
- **Protocol suite 'Vault Street primeUSD'**: 2 contracts — `0x8cda03e2…`(Ethereum), `0x7ea76108…`(Ethereum)
- **Protocol suite 'Panoptic V2'**: 2 contracts — `0x00000000…`(Ethereum), `0x00000000…`(Ethereum)

## Older resolved contracts (>90d — outside the recency window, listed for completeness)

These carry real value and custom logic but are **not recently deployed** (often a protocol's older core, or canonical shared infrastructure such as Uniswap position managers that adapters merely reference). De-prioritised vs the list above.

- **Arbitrum** `0x08e466fb09617d16ed27da9ea43ba601665f3b89` · 100.7d · DefiLlama:Basalt Vault · holds ≈$120k · Yield — part of protocol 'Basalt Vault' (contract: VaultCoreNftFactory)
- **Ethereum** `0x0000f07d2b5f1ddf3244b8780f972f306efd2888` · 105.6d · DefiLlama:SATO · holds ≈$2.34M · Dexs — part of protocol 'SATO' (contract: SatoHook)
- **Ethereum** `0x50ae1e4a612a4623b747aeefb30afba82804e12c` · 107.5d · DefiLlama:NUVA · holds ≈$5.16M · Yield — part of protocol 'NUVA' (contract: ERC1967Proxy)
- **Ethereum** `0xb5c50c5d5f038404f85970b7f5b7259c4ac0e198` · 108.6d · DefiLlama:Sera · holds ≈$154k · Dexs — part of protocol 'Sera' (contract: Sera)
- **Ethereum** `0xc7d4fd2638e6630c8c61329878676b88a8a24d43` · 108.6d · DefiLlama:Sera · holds ≈$154k · Dexs — part of protocol 'Sera' (contract: Vault)
- **Ethereum** `0x57c3571f10767e49c9d7b60feb6c67804783b7ae` · 128.2d · DefiLlama:wstGBP · holds ≈$114k · RWA — part of protocol 'wstGBP' (contract: MaseerOne)
- **BNB Chain** `0xa55d5ce984e9e933732cdf51095af8f3fb374ac8` · 156.0d · DefiLlama:UNCX Network V4 · holds ≈$24k · Token Locker — part of protocol 'UNCX Network V4' (contract: UNCX-V4-LOCK)
- **Base** `0x0d5d12de1cc71060a38f25dd9d24da1dd6eb705a` · 195.9d · DefiLlama:Surge Credit · holds ≈$399k · Lending — part of protocol 'Surge Credit' (contract: TransparentUpgradeableProxy)
- **Ethereum** `0x7fe802b891734db681b7353bff9e6c85ce0ab200` · 201.3d · DefiLlama:Saffron Vaults · holds ≈$56k · Yield — part of protocol 'Saffron Vaults' (contract: RestrictedVaultFactory)
- **Arbitrum** `0xfd52659dd221356e0f703cfa070c1213a0a1575b` · 214.0d · DefiLlama:UNCX Network V4 · holds ≈$37k · Token Locker — part of protocol 'UNCX Network V4' (contract: UniV4LiquidityLockerV3)
- **BNB Chain** `0xfd52659dd221356e0f703cfa070c1213a0a1575b` · 214.0d · DefiLlama:UNCX Network V4 · holds ≈$24k · Token Locker — part of protocol 'UNCX Network V4' (contract: UNCX-V4-LOCK)
- **Ethereum** `0x147aeca171a79466fe9e2c03f21b45155ff403f8` · 229.8d · DefiLlama:UNCX Network V4 · holds ≈$1.38M · Token Locker — part of protocol 'UNCX Network V4' (contract: UniV4LiquidityLockerV3)
- **Ethereum** `0x7c5f5a4bbd8fd63184577525326123b519429bdc` · 241.3d · DefiLlama:UNCX Network V4 · holds ≈$1.38M · Token Locker — part of protocol 'UNCX Network V4' (contract: PositionManager)
- **Arbitrum** `0xd4e8582e36af0e0d5c1bcd8303984870b086d3d2` · 244.1d · DefiLlama:Saffron Vaults · holds ≈$111k · Yield — part of protocol 'Saffron Vaults' (contract: RestrictedVaultFactory)
- **Ethereum** `0xd4e8582e36af0e0d5c1bcd8303984870b086d3d2` · 274.3d · DefiLlama:Saffron Vaults · holds ≈$56k · Yield — part of protocol 'Saffron Vaults' (contract: VaultFactory)
- **Ethereum** `0x8888888199b2df864bf678259607d6d5ebb4e3ce` · 306.0d · DefiLlama:USDCx · holds ≈$59.13M · Stablecoin Wrapper — part of protocol 'USDCx' (contract: ERC1967Proxy)
- **Arbitrum** `0x62d61d5695013a5aa29a628b83d91e240984b613` · 367.0d · DefiLlama:UNCX Network V4 · holds ≈$37k · Token Locker — part of protocol 'UNCX Network V4' (contract: UniV4LiquidityLockerV2)
- **BNB Chain** `0x62d61d5695013a5aa29a628b83d91e240984b613` · 367.0d · DefiLlama:UNCX Network V4 · holds ≈$24k · Token Locker — part of protocol 'UNCX Network V4' (contract: UNCX-V4-LOCK)
- **Ethereum** `0x27f6c8289550fce67f6b50bed1f519966afe5287` · 380.6d · DefiLlama:wstGBP · holds ≈$114k · RWA — part of protocol 'wstGBP' (contract: TransparentUpgradeableProxy)
- **Arbitrum** `0x7c5f5a4bbd8fd63184577525326123b519429bdc` · 401.3d · DefiLlama:UNCX Network V4 · holds ≈$37k · Token Locker — part of protocol 'UNCX Network V4' (contract: PositionManager)
- **Arbitrum** `0xbd216513d74c8cf14cf4747e6aaa6420ff64ee9e` · 401.3d · DefiLlama:UNCX Network V4 · holds ≈$37k · Token Locker — part of protocol 'UNCX Network V4' (contract: PositionManager)
- **Ethereum** `0x30529ac67d5ac5f33a4e7fe533149a567451f023` · 448.4d · DefiLlama:UNCX Network V4 · holds ≈$1.38M · Token Locker — part of protocol 'UNCX Network V4' (contract: UniV4LiquidityLockerV2)
- **Ethereum** `0x6a76da1eb2cbe8b0d52cfe122c4b7f0ca5a940ef` · 551.5d · DefiLlama:UNCX Network V4 · holds ≈$1.38M · Token Locker — part of protocol 'UNCX Network V4' (contract: UniV4LiquidityLocker)
- **Base** `0x1ec811ad6039e33b86458cdb267667af083261ed` · 561.4d · DefiLlama:UNCX Network V4 · holds ≈$840k · Token Locker — part of protocol 'UNCX Network V4' (contract: UniV4LiquidityLocker)
- **BNB Chain** `0x1ec811ad6039e33b86458cdb267667af083261ed` · 561.4d · DefiLlama:UNCX Network V4 · holds ≈$24k · Token Locker — part of protocol 'UNCX Network V4' (contract: UNCX-V4-LOCK)
- **Ethereum** `0xbd216513d74c8cf14cf4747e6aaa6420ff64ee9e` · 570.4d · DefiLlama:UNCX Network V4 · holds ≈$1.38M · Token Locker — part of protocol 'UNCX Network V4' (contract: PositionManager)
- **Base** `0x7c5f5a4bbd8fd63184577525326123b519429bdc` · 572.3d · DefiLlama:UNCX Network V4 · holds ≈$840k · Token Locker — part of protocol 'UNCX Network V4' (contract: PositionManager)
- **Arbitrum** `0xd88f38f930b7952f2db2432cb002e7abbf3dd869` · 572.4d · DefiLlama:UNCX Network V4 · holds ≈$37k · Token Locker — part of protocol 'UNCX Network V4' (contract: PositionManager)
- **Ethereum** `0x50c42deacd8fc9773493ed674b675be577f2634b` · 583.8d · DefiLlama:SODAX · holds ≈$292k · Bridge — part of protocol 'SODAX' (contract: UpdateManager)
- **Arbitrum** `0x47c031236e19d024b42f8ae6780e44a573170703` · 1139.8d · DefiLlama:Basalt Vault · holds ≈$55.20M · Yield — part of protocol 'Basalt Vault' (contract: MarketToken)
- **Arbitrum** `0x6bd780e7fdf01d77e4d475c821f1e7ae05409072` · 1413.3d · DefiLlama:Basalt Vault · holds ≈$6.36M · Yield — part of protocol 'Basalt Vault' (contract: DolomiteMargin)
- **Arbitrum** `0xc36442b4a4522e871399cd717abdd847ab11fe88` · 1902.6d · DefiLlama:Saffron Vaults · holds ≈$111k · Yield — part of protocol 'Saffron Vaults' (contract: NonfungiblePositionManager)
- **Ethereum** `0xc36442b4a4522e871399cd717abdd847ab11fe88` · 1930.4d · DefiLlama:Saffron Vaults · holds ≈$56k · Yield — part of protocol 'Saffron Vaults' (contract: NonfungiblePositionManager)
- **Ethereum** `0x0d88ed6e74bbfd96b831231638b66c05571e824f` · 3269.3d · DEX pool:AVT · holds ≈$17k · custom fund logic (DSToken)

## Recent protocols with confirmed TVL — address not auto-resolved (resolve manually next)

Real, recently-listed protocols on the target chains whose money-holding contracts my automated adapter pass could not pin to an address (dynamic config / factory-enumerated / on-chain registry). Listed so the sweep stays broad — each is worth a manual address resolution.

- **SODAX** — Bridge · Arbitrum, Base, BNB Chain, Ethereum · TVL ~$1.85M · listed 5.2d ago · DefiLlama slug `sodax`
- **Agua** — Onchain Capital Allocator · Ethereum · TVL ~$14.82M · listed 13.3d ago · DefiLlama slug `agua`
- **Textile FX** — Dexs · Base, BNB Chain, Ethereum · TVL ~$406k · listed 13.3d ago · DefiLlama slug `textile-fx`
- **Webot** — CEX · Ethereum · TVL ~$2.39M · listed 17.0d ago · DefiLlama slug `webot`
- **Surge Credit** — Lending · Base · TVL ~$813k · listed 18.2d ago · DefiLlama slug `surge-credit`
- **SUBFROST** — Bridge · Ethereum · TVL ~$7.22M · listed 18.5d ago · DefiLlama slug `subfrost`
- **TermFinance Parity** — Risk Curators · Arbitrum, Ethereum · TVL ~$6.32M · listed 18.5d ago · DefiLlama slug `termfinance-parity`
- **Saffron Vaults** — Yield · Arbitrum, Base, BNB Chain, Ethereum · TVL ~$454k · listed 20.0d ago · DefiLlama slug `saffron-vaults`
- **ATOMA** — Basis Trading · Arbitrum · TVL ~$299k · listed 20.0d ago · DefiLlama slug `atoma`
- **XGLD** — Stablecoin Wrapper · Base, BNB Chain, Ethereum · TVL ~$8.99M · listed 24.1d ago · DefiLlama slug `xgld`
- **Ammalgam Vaults** — Yield · Ethereum · TVL ~$1.28M · listed 24.2d ago · DefiLlama slug `ammalgam-vaults`
- **wstGBP** — RWA · Ethereum · TVL ~$114k · listed 25.3d ago · DefiLlama slug `wstgbp`
- **Poppie** — Lending · BNB Chain · TVL ~$157k · listed 26.2d ago · DefiLlama slug `poppie`
- **TownSquare Loop Vaults** — Leveraged Farming · Base · TVL ~$176k · listed 31.0d ago · DefiLlama slug `townsquare-loop-vaults`
- **Y10K Capital** — Risk Curators · Ethereum · TVL ~$32.40M · listed 32.2d ago · DefiLlama slug `y10k-capital`
- **SATO** — Dexs · Ethereum · TVL ~$2.14M · listed 33.4d ago · DefiLlama slug `sato`
- **Basalt Vault** — Yield · Arbitrum · TVL ~$120k · listed 35.4d ago · DefiLlama slug `basalt-vault`
- **ADI Bridge** — Canonical Bridge · Ethereum · TVL ~$4.53M · listed 37.3d ago · DefiLlama slug `adi-bridge`
- **Birch Hill** — Risk Curators · Base · TVL ~$101k · listed 39.2d ago · DefiLlama slug `birch-hill`
- **Byzanlink RWA Markets** — RWA · Ethereum · TVL ~$1.47M · listed 39.4d ago · DefiLlama slug `byzanlink-rwa-markets`
- **NUVA** — Yield · Ethereum · TVL ~$5.24M · listed 40.9d ago · DefiLlama slug `nuva`
- **Robinhood Chain Bridge** — Canonical Bridge · Ethereum · TVL ~$313.29M · listed 41.4d ago · DefiLlama slug `robinhood-chain-bridge`
- **Sera** — Dexs · Ethereum · TVL ~$154k · listed 44.2d ago · DefiLlama slug `sera`
- **Circle Gateway** — Cross Chain Bridge · Ethereum · TVL ~$59.23M · listed 48.1d ago · DefiLlama slug `circle-gateway`
- **USDCx** — Stablecoin Wrapper · Ethereum · TVL ~$59.13M · listed 52.3d ago · DefiLlama slug `usdcx`
- **BrownFi V3** — Dexs · Arbitrum · TVL ~$155k · listed 62.0d ago · DefiLlama slug `brownfi-v3`
- **Metric V2** — Dexs · Arbitrum, Base, BNB Chain, Ethereum · TVL ~$4.43M · listed 66.4d ago · DefiLlama slug `metric-v2`
- **Hyperbeat USD** — Lending · Ethereum · TVL ~$1.75M · listed 66.4d ago · DefiLlama slug `hyperbeat-usd`

## Excluded (transparency — the bar)

39 enriched contracts were dropped. By reason:

- 27× bare token, no custom logic
- 9× resolved addr is a plain token
- 3× no real value detected

## Method & limits

- **Discovery.** DEX side: GeckoTerminal new/trending pools per chain (recent tokens with live traded liquidity). Protocol side: DefiLlama recently-listed protocols (TVL ≥ $100k, listed ≤ ~75d) on the four chains, resolved to money-holding contracts via their public TVL-adapter source (one config hop where the adapter delegates).
- **On-chain enrichment.** Ethereum & Arbitrum via Etherscan V2; **Base via Blockscout** (the free Etherscan V2 key does not cover Base or BNB Chain); **BNB Chain via public RPC only** — no explorer API was available on the supplied keys, so BNB-Chain custom logic is inferred from **runtime-bytecode function selectors** and holdings from a blue-chip basket, not verified source. Those rows are marked UNVERIFIED and are the right shape for the code-reading stage to confirm.
- **Age** is deploy time where the explorer gives it; otherwise a clearly-labelled proxy (first-pool time for tokens, DefiLlama listing time for protocols).
- **Depth.** One adapter hop and one proxy→implementation hop; no dependency tracing beyond that, no simulation. A candidate is **not** rejected because a current parameter or external feed makes a path unreachable today — that is the next stage's call with code in hand.
- **Not filtered here:** deliberate self-backdoor 'rug' intent (needs the code read) and clean-template maturity are left for the next stage; flagged, not excluded. Powerful admins, known-team affiliation, and small size are deliberately **not** grounds for exclusion.
