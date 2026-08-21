from eth_utils import keccak
sigs = [
 "mint(uint256)","redeem(uint256)","redeemUnderlying(uint256)","borrow(uint256)","repayBorrow(uint256)",
 "repayBorrowBehalf(address,uint256)","liquidateBorrow(address,uint256,address)","transfer(address,uint256)",
 "transferFrom(address,address,uint256)","approve(address,uint256)","allowance(address,address)","balanceOf(address)",
 "balanceOfUnderlying(address)","getAccountSnapshot(address)","borrowRatePerBlock()","supplyRatePerBlock()",
 "totalBorrowsCurrent()","borrowBalanceCurrent(address)","borrowBalanceStored(address)","exchangeRateCurrent()",
 "exchangeRateStored()","getCash()","accrueInterest()","seize(address,address,uint256)","sweepToken(address)",
 "_addReserves(uint256)","_reduceReserves(uint256)","_setReserveFactor(uint256)","_setInterestRateModel(address)",
 "_setComptroller(address)","_setPendingAdmin(address)","_acceptAdmin()","_setWhitelist(address)",
 "totalSupply()","name()","symbol()","decimals()","admin()","pendingAdmin()","comptroller()","interestRateModel()",
 "reserveFactorMantissa()","accrualBlockNumber()","borrowIndex()","totalBorrows()","totalReserves()","underlying()",
 "isCToken()","protocolSeizeShareMantissa()","initialExchangeRateMantissa()","whitelist()",
 "_delegateCompLikeTo(address)","delegateToImplementation(bytes)","delegateToViewImplementation(bytes)",
 "implementation()","_setImplementation(address,bool,bytes)","accountTokens(address)","transferAllowances(address,address)",
 "borrowBalanceStoredInternal(address)","mint()","repayBorrow()","liquidateBorrow(address,address)",
]
m={keccak(text=s)[:4].hex():s for s in sigs}
push4=set(l.strip() for l in open("data/delegate_push4.txt") if len(l.strip())==8)
known={s:m[s] for s in push4 if s in m}
unknown=[s for s in push4 if s not in m]
print("KNOWN selectors matched:")
for s,n in sorted(known.items(), key=lambda x:x[1]): print(f"  {s}  {n}")
print(f"\nUNMATCHED PUSH4 ({len(unknown)}): (may be selectors of unlisted fns OR non-selector constants)")
print("  "+" ".join(sorted(unknown)))
