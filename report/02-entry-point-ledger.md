# Entry‑point ledger

Selectors extracted mechanically from **deployed runtime bytecode** dispatchers (PUSH4 + `EQ` pattern),
`scripts/selext.py` / `/tmp/cl/selext2.py`. Two code surfaces an unprivileged caller can reach: the
**market** (CErc20Delegator → CErc20Delegate logic) and the **Comptroller**.

## A. Market (CErc20Delegate logic) — 57 dispatcher selectors, all resolved

Value‑moving, unprivileged‑reachable (the set that got deep treatment):

| Selector | Function | Guard / why not exploitable |
|---|---|---|
| `a0712d68` | `mint(uint256)` | `nonReentrant` + `_checkWhitelist(msg.sender)` (only enforced if market's whitelist set & active → caLAC/caRPC). `mintFresh` uses pre‑transfer exchange rate then `div_(actualMintAmount,rate)`; canonical. |
| `db006a75` / `852a12e3` | `redeem` / `redeemUnderlying` | `nonReentrant`; `redeemAllowed` liquidity check; `getCashPrior()<amount` guard; state written before `doTransferOut`. Canonical. |
| `c5ebeaec` | `borrow(uint256)` | `nonReentrant`; `borrowAllowed` (price≠0, borrow cap, `getHypotheticalAccountLiquidity` shortfall); debt written before transfer. Canonical. |
| `0e752702` / `2608f818` | `repayBorrow` / `repayBorrowBehalf` | `nonReentrant`; balance‑delta repay; canonical. |
| `f5e3c462` | `liquidateBorrow(address,uint256,address)` | `nonReentrant`; requires borrower shortfall; seize via `liquidateCalculateSeizeTokens`; canonical. |
| `b2a02ff1` | `seize(address,address,uint256)` | callable only by another listed cToken (`seizeAllowed`); canonical in‑kind guard. |
| `a9059cbb`/`23b872dd` | `transfer`/`transferFrom` | `nonReentrant`; `transferAllowed` (redeem‑style liquidity check); no self‑transfer; canonical. Note: **not** whitelist‑gated (see rebuttal R‑7). |
| `095ea7b3` | `approve` | ERC‑20 allowance; no value move. |
| `3e941010` | `_addReserves(uint256)` | anyone may donate to reserves; increases reserves, not attacker balance. Canonical. |
| `1be19560` | `sweepToken(address)` | **admin‑only**; cannot sweep `underlying`. |
| `601a0bf1`,`fca7820b`,`f2b3abbd`,`4576b5db`,`b71d1a0c`,`e9c714f2`,`fe881bda`,`7f1e06be`,`56e67728`,`153ab505`,`1a31d465`,`99d8c1b4` | `_reduceReserves`,`_setReserveFactor`,`_setInterestRateModel`,`_setComptroller`,`_setPendingAdmin`,`_acceptAdmin`,`_setWhitelist`,`_delegateCompLikeTo`,`_becomeImplementation`,`_resignImplementation`,`initialize`(×2) | **admin/one‑time‑init‑gated.** `_reduceReserves` admin‑only; setters admin‑only; `initialize` guarded by `accrualBlockNumber==0 && borrowIndex==0`. |
| views | `balanceOf`,`allowance`,`getAccountSnapshot`,`exchangeRateStored/Current`,`borrowBalance*`,`getCash`,`accrueInterest`,`totalSupply/Borrows/Reserves`,`borrowIndex`,`accrualBlockNumber`,`reserveFactorMantissa`,`protocolSeizeShareMantissa`,`comptroller`,`interestRateModel`,`admin`,`pendingAdmin`,`underlying`,`whitelist`,`implementation`,`isCToken`,`name`,`symbol`,`decimals`,`initialExchangeRateMantissa`, `supply/borrowRatePerBlock`, `69ab3250`=`NO_ERROR()` | read‑only. `69ab3250` confirmed by simulation to return `0` — a public `NO_ERROR()` constant getter, no state. |

Reconciliation: **57 dispatcher selectors = 57 rows** (grouped). No wildcards; every selector resolved to
a name including the 5 initially‑unnamed (`_resignImplementation`, `_becomeImplementation`, two
`initialize` overloads, `NO_ERROR()`).

## B. Comptroller — 80 dispatcher selectors

Split (by the reachability gate): the unprivileged, value‑relevant policy hooks are the `*Allowed`
functions and `enterMarkets`/`exitMarket`/`claimComp`; all others are **views** or **admin‑only setters**
(`_setPriceOracle`, `_setCollateralFactor`, `_supportMarket`, `_set*Paused`, `_setMarketBorrowCaps`,
`_grantComp`, `_setCompSpeeds`, `_become`, `fixBadAccruals`). Deep‑treated:

| Function | Guard / why not exploitable |
|---|---|
| `enterMarkets` / `exitMarket` | membership bookkeeping; `exitMarket` blocked if it would create shortfall or outstanding borrow. Canonical. |
| `mintAllowed` | reverts if `mintGuardianPaused`; checks listed; no price/liquidity effect (mint can't create shortfall). Canonical. |
| `borrowAllowed` | `!borrowGuardianPaused`; listed; **price ≠ 0**; borrow cap; `getHypotheticalAccountLiquidity` shortfall==0. Canonical. |
| `redeem/repay/liquidate/seize/transferAllowed` | canonical liquidity/pause/listing checks; `liquidateBorrowAllowed` enforces shortfall>0 and close‑factor cap; `seizeAllowed` requires both markets listed & same comptroller. |
| `liquidateCalculateSeizeTokens` | pure price math; reverts on price 0. Canonical. |
| `fixBadAccruals` | **admin‑only + one‑time** `proposal65FixExecuted`; touches only `compAccrued/compReceivable`. |
| `_grantComp` / `claimComp` | COMP distribution — **inert**: `getCompAddress()==0x0` and all `comp{Supply,Borrow}Speeds==0` (all markets `isComped==false`), so `compAccrued` never grows and `grantCompInternal` has no token to move. Not a value lever. |

All admin setters require `msg.sender == admin` (the Safe) or `adminOrInitializing()`. Confirmed by
reading `Comptroller.sol`. No unprivileged path mutates CF, listing, oracle, or pause state.

**Coverage claim:** market 57/57 selectors accounted for (deep on the ~11 value‑moving, one‑line on the
rest); comptroller 80 selectors — ~10 unprivileged policy hooks + `enterMarkets/exitMarket/claimComp`
deep‑treated, remainder dispositioned as views and admin‑only setters, all matching canonical
Compound V2.
