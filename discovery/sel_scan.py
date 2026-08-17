"""Bytecode function-selector scan for BSC (no explorer source available)."""
from keccak import selector

SIG_GROUPS = {
    "staking/reward": [
        "stake(uint256)", "stake(uint256,uint256)", "unstake(uint256)",
        "getReward()", "claimReward()", "claimRewards()", "earned(address)",
        "rewardPerToken()", "notifyRewardAmount(uint256)", "withdraw(uint256)",
        "exit()", "stakeFor(address,uint256)", "pendingReward(address)",
        "pendingReward(uint256,address)", "harvest()", "harvest(uint256)",
    ],
    "vault/4626": [
        "deposit(uint256,address)", "mint(uint256,address)",
        "withdraw(uint256,address,address)", "redeem(uint256,address,address)",
        "totalAssets()", "convertToShares(uint256)", "convertToAssets(uint256)",
        "previewDeposit(uint256)", "previewRedeem(uint256)", "asset()",
    ],
    "lending": [
        "borrow(uint256)", "repay(uint256)", "repayBorrow(uint256)",
        "redeemUnderlying(uint256)", "accrueInterest()", "liquidateBorrow(address,uint256,address)",
        "supply(address,uint256,address,uint16)", "borrowBalanceCurrent(address)",
        "exchangeRateCurrent()", "getAccountLiquidity(address)", "seize(address,address,uint256)",
    ],
    "reflection/tax": [
        "reflect(uint256)", "deliver(uint256)", "reflectionFromToken(uint256,bool)",
        "tokenFromReflection(uint256)", "isExcludedFromReward(address)", "totalFees()",
        "excludeFromReward(address)", "includeInReward(address)", "isExcludedFromFee(address)",
        "excludeFromFee(address)", "setTaxFeePercent(uint256)", "swapAndLiquify(uint256)",
    ],
    "dividend": [
        "claimDividend()", "withdrawDividend()", "dividendOf(address)",
        "distributeDividends()", "withdrawableDividendOf(address)", "processAccount(address,bool)",
    ],
    "vesting/claim": [
        "claim()", "claim(uint256)", "claim(address)", "release()", "release(address)",
        "vestedAmount(uint256)", "withdrawTokens()", "unlock()", "claimTokens()",
    ],
    "rebase": ["rebase()", "rebase(uint256,uint256)", "rebase(int256)"],
    "tax/trading-controls": [
        "openTrading()", "enableTrading()", "removeLimits()", "setFees(uint256,uint256)",
        "setFee(uint256)", "setMaxWallet(uint256)", "setMaxTxnAmount(uint256)",
        "setMaxTx(uint256)", "manualSwap()", "manualSend()", "swapBack()",
        "setSwapEnabled(bool)", "excludeFromFees(address,bool)", "excludeFromFees(address)",
        "excludeFromMaxTransaction(address,bool)", "updateBuyFees(uint256,uint256,uint256)",
        "updateSellFees(uint256,uint256,uint256)", "clearStuckBalance()",
        "withdrawStuckTokens(address)", "reduceFee(uint256)", "removeStuckToken(address)",
        "rescueETH()", "rescueERC20(address,uint256)", "setTradingEnabled(bool)",
    ],
    "bridge/xchain": [
        "sendFrom(address,uint16,bytes,uint256,address,address,bytes)",
        "send(uint16,bytes,uint256,address,bytes)", "outboundTransfer(address,address,uint256,uint256,uint256,bytes)",
        "relayTokens(address,address,uint256)", "deposit(address,address,uint256,bytes)",
        "depositERC20(address,address,uint256,uint32,bytes)", "lockAndMint(uint256,string,bytes)",
        "bridge(address,uint256,uint256)", "xcall(string,string,bytes,bytes)",
    ],
    "redeem/mint-backed": [
        "redeem(uint256)", "mint(uint256)", "redeemFor(address,uint256)",
        "requestRedeem(uint256)", "requestWithdrawal(uint256)", "settle()",
        "settle(uint256)", "fulfillRedeem(uint256,address)",
    ],
}

# Precompute selector -> (group, sig)
SEL_MAP = {}
for grp, sigs in SIG_GROUPS.items():
    for s in sigs:
        SEL_MAP[selector(s)] = (grp, s)


def scan_bytecode(code_hex):
    """Return {group: [sigs...]} for selectors present in runtime bytecode."""
    if not code_hex:
        return {}
    h = code_hex.lower()
    if h.startswith("0x"):
        h = h[2:]
    found = {}
    for sel, (grp, sig) in SEL_MAP.items():
        if sel in h:
            found.setdefault(grp, []).append(sig)
    return found
