# Dependency map — state edges, compositions, edge states

## State → {writers} / {readers} edge list (per market, canonical Compound V2)

| State | Writers | Readers | Composition risk examined |
|---|---|---|---|
| `totalSupply`, `accountTokens[a]` | mint(+), redeem(−), seize(±), transfer(±) | exchangeRate, liquidity, redeem | First‑depositor/donation inflation (R‑1). Seize/transfer bounded by liquidity checks. |
| `totalBorrows`, `accountBorrows[a]`, `borrowIndex` | borrow(+), repay(−), accrueInterest(+) | exchangeRate, liquidity, seize math | Interest accrual monotonic; `borrowRate ≤ borrowRateMaxMantissa` enforced in `accrueInterest`. |
| `totalReserves` | accrueInterest(+), _addReserves(+), _reduceReserves(−, admin), seize(+) | exchangeRate | reserves reduce cash‑available but not user balances; admin‑only reduce. |
| `getCash()` = `underlying.balanceOf(this)` | any underlying transfer in/out | exchangeRate, redeem/borrow availability | Donation (direct transfer in) raises exchangeRate — see R‑1. |
| `exchangeRateStored` = (cash+borrows−reserves)/supply | derived | mint amount, redeem amount, seize amount, liquidity | Read‑then‑use within a call examined for self‑staleness (R‑5). |
| `markets[c].collateralFactorMantissa`, `.isListed` | `_setCollateralFactor`,`_supportMarket` (admin) | liquidity math | admin‑only; not attacker‑writable. |
| `oracle price` (per feed) | Chainlink / Capyfi keeper / admin fixed | liquidity, borrow, liquidation, seize | Feed writability analyzed in `01` §2; unprivileged write impossible (R‑2/R‑3). |
| `whitelist`, `whitelist.isActive/isWhitelisted` | `_setWhitelist`(admin) / whitelist owner | `mint` gate | Gates caLAC/caRPC mint (R‑4). |

Only these pairs can compose. Because the core is canonical Compound V2, the classic compositions are the
relevant ones; each was walked:

## Compositions / sequences / edge states walked

1. **Distort reserve/price then harvest.** The only reader that prices collateral is
   `getHypotheticalAccountLiquidityInternal`, reading `oracle.getUnderlyingPrice`. An attacker can move a
   price only by moving a *feed*, which is impossible for genuine Chainlink and gated for Capyfi
   (owner/keeper). ⇒ no atomic "shift price → over‑borrow". (R‑2, R‑3.)
2. **Reentrancy / read‑only reentrancy.** All state‑changing market entries are `nonReentrant`; CEther
   `doTransferOut` uses `transfer` (2300 gas). Cross‑market read‑only reentrancy would need an underlying
   with a transfer hook; the underlyings are plain OZ ERC‑20 (WBTC/USDC/USDT and OZ‑upgradeable LAC/RPC,
   wrapped‑fiat) with no attacker‑controllable callback. ⇒ not reachable. (R‑6.)
3. **Self‑stale value in one call.** `mintFresh` snapshots `exchangeRate` before `doTransferIn`, then
   mints `actualMintAmount/rate`; `redeemFresh`/`seizeInternal` likewise use the pre‑move stored rate.
   These are the canonical Compound orderings; `doTransferIn` returns the *measured* delta, so
   fee‑on‑transfer cannot inflate credit. No recompute‑needed gap. (R‑5.)
4. **Splitting.** mint/redeem/borrow/repay are linear in amount (`div_`/`mul_ScalarTruncate` truncate
   toward protocol); N small calls never yield more underlying than one large call. Interest accrues per
   block, not per call. ⇒ no split profit.
5. **Edge states at snapshot.** No live market has `totalSupply == 0` (all seeded). caWMXN
   (supply 1e12, cash 200e18) and caWCOP (supply 2.5e14) are the smallest but CF 0 and seeded. First
   depositor window closed (R‑1).
6. **Cross‑settlement boundary.** `accrueInterest` is called at the top of every mutating path
   (`*Internal`), and liquidation accrues both markets. No un‑accrued read feeds a value decision.

**Denominator:** 8 state families × their writer/reader pairs above; every pair dispositioned. No
composition yields an unprivileged profit.
