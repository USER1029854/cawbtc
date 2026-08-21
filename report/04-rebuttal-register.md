# Rebuttal register — candidates considered and why each dies

Each entry cites the specific guard/fact that closes it. "Killed" = does not clear the reachability gate.

**R‑1 — First‑depositor / donation exchange‑rate inflation.**
Classic CToken attack (mint dust → donate underlying to inflate `exchangeRate` → victim's mint rounds to
0). *Killed:* every live market is seeded (`totalSupply>0`, `01` §1). With initial‑rate scale ~`2e26`,
to push `exchangeRate` high enough that a victim depositing ~1 token rounds to 0 requires adding cash on
the order of `1e36 × totalSupply / 1e18` — for caWMXN (supply 1e12) that is ~1e30 wMXN‑wei ≫ 80,383e18
total supply of wMXN; economically impossible. Would only reopen on a *new, unseeded* market (privileged,
future). CF 0 on the small markets removes even the leverage.

**R‑2 — Oracle manipulation by an unprivileged attacker.**
*Killed:* the collateral assets a non‑whitelisted attacker can freely supply (WBTC/USDC/USDT/ETH) are all
priced by genuine Chainlink (owner `0x21f7…73ca`) or Compound's immutable `WBTCPriceFeed`; none is
writable by an outsider. The admin‑controlled `CapyfiAggregatorV3.updateAnswer` is `onlyAuthorized`
(`…CapyfiAggregatorV3.sol`, modifier `onlyAuthorized`). No unprivileged price write exists.

**R‑3 — Missing oracle staleness → over‑borrow against a stale price.**
`getUnderlyingPrice` ignores `updatedAt` (`ChainlinkPriceOracle.getUnderlyingPrice`). Real gap, and RPC's
feed is 36.4h stale now. *Killed as an unprivileged finding:* an attacker cannot cause a feed to go
stale, and profiting from an existing stale price requires the real price to have diverged (a market
event, out of scope) **and** the stale asset to be usable — RPC (the stale one) is whitelist‑gated at
mint (R‑4) and unacquirable in size (R‑4). Reported as Open question 2 because it is a live code weakness
that would become a finding if a freely‑suppliable CF>0 market were pointed at a stale‑prone feed.

**R‑4 — Illiquid admin‑priced collateral (LAC CF 0.60, RPC CF 0.50) drains liquid reserves.**
The one genuinely tempting path. *Killed by three independent, cited guards:*
(a) **Whitelist mint gate** — `CToken.mintInternal` runs `_checkWhitelist(msg.sender)`; caLAC/caRPC
`whitelist()` = `0x302a893b…` with `isActive()==true` and arbitrary address `isWhitelisted==false`, so a
non‑whitelisted attacker cannot mint caLAC/caRPC. (b) **No free collateral** — LAC has no mint function
(fixed supply); RPC `mint` is `MINTER_ROLE`‑gated. (c) **No cheap acquisition** — LAC has no Uniswap‑V2
pool (WETH/USDC both `0x0`); RPC's only pool (`0x01f822…0623`) holds 480 RPC / 0.0021 WETH ≈ **$4.90**
total, at an implied price ($0.0102) essentially equal to the oracle ($0.0101) — buying meaningful size
is impossible. Even a whitelist compromise leaves (b)+(c). Net: not unprivileged‑exploitable.

**R‑5 — Self‑stale/CEI ordering bug in mint/redeem/seize.**
*Killed:* orderings are canonical Compound V2; `doTransferIn` returns the *measured* balance delta
(`CErc20.doTransferIn`), defeating fee‑on‑transfer/inflation‑via‑transfer; exchange rate used is the
pre‑interaction stored rate; state written before external transfer in all paths.

**R‑6 — Reentrancy (single & cross‑market, read‑only).**
*Killed:* all mutating market entries `nonReentrant`; CEther `doTransferOut` = `to.transfer` (2300 gas);
underlyings expose no attacker‑controlled transfer callback (plain/OZ ERC‑20). Liquidation seizes via
internal call when collateral==borrowed market (avoids external reentry).

**R‑7 — Whitelist bypass via transfer (receive caLAC/caRPC without minting).**
`transferTokens` is not whitelist‑gated, so a whitelisted holder *could* transfer caLAC/caRPC to an
outsider, who could then use it as collateral. *Killed as unprivileged:* requires a cooperating
whitelisted party (privileged), and there is no market in caLAC/caRPC for an outsider to buy them.

**R‑8 — `sweepToken` / `_reduceReserves` / `_grantComp` value exits.**
*Killed:* all admin‑only. `sweepToken` additionally cannot target `underlying`.

**R‑9 — `fixBadAccruals` re‑entry / balance rewrite.**
*Killed:* `require(msg.sender==admin)` + `require(!proposal65FixExecuted)`; touches only COMP accrual
accounting, not token balances.

**R‑10 — Two ETH markets share native ETH.**
*Killed:* independent contracts with independent `address(this).balance`; no shared state; the deprecated
one has CF 0 + mint paused and ~0.037 ETH. No cross‑drain.

**R‑11 — Borrow an admin/fixed‑priced asset cheaply (wMXN/wCOP/UXD).**
*Killed:* borrowing requires posting real (Chainlink‑priced) collateral; borrowing an underpriced fiat
token yields illiquid tokens you cannot profitably sell, and the price is admin‑set (privileged). CF 0 on
those markets means they contribute nothing to your own collateral either. No disproportionate gain.

## Adversarial synthesis (arguing the system IS exploitable)
Best available attack from what was found: *acquire RPC on Uniswap → supply to caRPC → borrow USDC/ETH →
walk, leaving bad debt priced by a 36h‑stale, admin‑controlled feed.* **Weakest link:** the
`_checkWhitelist` gate on `mintInternal` — caRPC's whitelist is active and the attacker isn't listed, so
step 2 reverts. Attempt to strengthen the link with R‑7 (get caRPC by transfer instead of mint): no
holder will transfer and no caRPC market exists to buy from. Attempt to strengthen with R‑3 (staleness):
even granting a stale‑high RPC price, steps 1–2 still fail at the same gate, and the RPC pool caps
acquisition at ~$4.90. The chain collapses at a **cited on‑chain guard** (`whitelist.isActive()==true`,
`isWhitelisted(attacker)==false`), not at an assumption. No residual unprivileged path survives.
