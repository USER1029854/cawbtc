# Security Audit — Capyfi (CompoundV2 fork), Ethereum mainnet

**Target handed off:** `caWBTC` market `0xda5928d59ece82808af2cbbe4f2872fea8e12cd6`, plus the
Comptroller (Unitroller) `0x0b9af1fd73885ad52680a1aeaa7a3f17ac702afa`, the oracle
`0xfba2712d3bbcf32c6e0178a21955b61fe1ff424a`, and 12 markets.

**Chain / snapshot:** Ethereum mainnet, block **25,800,215** (ts 1787275631 ≈ 2026‑08‑21). All
live values below are read at that block via Etherscan V2 `eth_call`/`eth_getStorageAt`/`eth_getCode`.

**System in one line:** A faithful, modernized (Solidity 0.8 + custom errors) **Compound V2** lending
deployment ("Capyfi", by the Ripio / LaChain group) with two custom additions: a **whitelist gate on
minting** and a **custom Chainlink‑style price oracle** whose feeds are a mix of genuine Chainlink
aggregators and **admin‑controlled "Chainlink‑compatible" feeds**.

---

## Verdict

**No finding clears the reachability gate (unprivileged + live + cheap). No unprivileged economic
drain or unauthorized‑access path was found.**

The lending core (CToken/CErc20/CEther/Comptroller) is byte‑for‑byte canonical Compound V2 logic
(verified — see `01-resolved-system.md` and `02-entry-point-ledger.md`); its known invariants hold. The
only non‑canonical, value‑relevant surface is the oracle, and every path by which an *unprivileged*
attacker could turn the oracle into stolen funds is closed by a guard I can cite:

- The illiquid, admin‑priced collateral tokens (**LAC**, **RPC**) are the only non‑standard assets with a
  non‑zero collateral factor, and **minting their cTokens is blocked by an active whitelist**
  (`CToken.mintInternal` → `_checkWhitelist`, whitelist `0x302a893b…` `isActive()==true`, arbitrary
  address not whitelisted). Neither token is publicly mintable, and neither is acquirable in size below
  its oracle price (LAC: no DEX pool; RPC: a single Uniswap‑V2 pool holding ~**$4.90** of liquidity whose
  implied price matches the oracle).
- Every collateral asset an unprivileged attacker *can* freely supply (WBTC, USDC, USDT, ETH) is priced
  by **genuine Chainlink** feeds, which the attacker cannot move.
- All wrapped‑fiat markets (wARS/wBRL/wMXN/wCOP) and UXD have **collateral factor 0** — supplying them
  grants zero borrowing power — so the quality of their feeds cannot be used to over‑borrow.

This verdict covers the **on‑chain code and current configuration**. It explicitly does **not** assert
the system is safe against its own operators: the deployment is governed by a single 4‑of‑N multisig and
an off‑chain price keeper that, between them, can set the price of the collateral‑bearing illiquid
markets. Those are the dominant risks and are documented below, but they are *privileged* actors and
therefore out of scope as findings per the reachability gate.

---

## Correction to the handoff premise (read this first)

The brief says the system "lends against illiquid wrapped‑fiat underlyings (wARS/wBRL/wMXN/wCOP…)."
**On‑chain, every wrapped‑fiat market has `collateralFactorMantissa == 0`** (verified in
`markets(cToken)` for all four — see `01-resolved-system.md`). In Compound math a 0 collateral factor
means the asset contributes **nothing** to `sumCollateral`, so those tokens **cannot be used as
collateral at all**. They are only *supplied* (to earn yield) and *borrowed* (against other collateral).
The assets that actually back borrowing are WBTC/USDC/USDT/ETH (genuine Chainlink) and **LAC (CF 0.60)
and RPC (CF 0.50)** — two Ripio/LaChain tokens priced by admin‑controlled feeds and gated by the
whitelist. So the real "illiquid collateral" question is about **LAC and RPC**, not the fiat tokens, and
that path is whitelist‑gated. This reframing is itself one of the more useful results here.

Two further premise notes: the "caETH" line actually resolves to **two** CEther deployments — one
**deprecated** (`0xbaa6…`, mint paused, CF 0, ~0.037 ETH left) and one **active** (`0x37de…`, CF 0.80,
~1,114 ETH). And the WBTC market's feed is not a plain Chainlink proxy but **Compound's own
`WBTCPriceFeed`** composing Chainlink WBTC/BTC × BTC/USD (immutable, non‑manipulable).

---

## Open questions (ranked by cost if they go the wrong way)

These are the things a reader should act on. None is an unprivileged exploit, but each is where this
deployment could lose funds, and the first two are live right now.

1. **Admin‑controlled prices on collateral‑bearing markets (LAC CF 0.60, RPC CF 0.50).** Their prices
   come from `CapyfiAggregatorV3` feeds whose `updateAnswer` is callable by the owner (the 4‑of‑N Safe
   `0x6c15e4…ed24`) or an authorized off‑chain keeper (operator `0x6a138bd6…` has added authorized
   addresses — `addAuthorizedAddress` txs on the feeds). Whoever holds an updater key can set LAC/RPC to
   an arbitrary price. That does **not** hand an outsider free funds (the whitelist blocks minting
   caLAC/caRPC, and existing borrowers' collateral is what a bad price would mis‑value), but a keeper‑key
   compromise or a bad push can create bad debt or wrongly (un)liquidate existing positions. **Settle
   by:** confirming the keeper key custody and setting `setBounds`/`boundChecksEnabled` on each feed
   (currently unset). Cost if wrong: up to the liquid reserves (~$4–5M, see below) if combined with a way
   to hold caLAC/caRPC.

2. **The oracle performs no staleness / round‑completeness validation.**
   `ChainlinkPriceOracle.getUnderlyingPrice` reads `latestRoundData()` but discards `updatedAt` and
   `answeredInRound`; it only rejects `answer <= 0`
   (`…_ChainlinkPriceOracle.sol` `getUnderlyingPrice`). A feed that silently stops updating is consumed
   as current. **The RPC feed is 36.4h stale right now** (last update ts 1787144651 vs 1787275631). This
   is a real code gap, but an unprivileged attacker cannot *induce* staleness, and the stale asset (RPC)
   is whitelist‑gated, so it is not an unprivileged finding today. It becomes one the moment a
   collateral‑bearing, freely‑suppliable market is pointed at a feed that can go stale. **Settle by:**
   adding a `require(updatedAt > block.timestamp - heartbeat)` and `answeredInRound >= roundId` per feed.

3. **Whitelist implementation not read.** `0x302a893b…` is an ERC1967 proxy; I confirmed its *behavior*
   (`isActive()==true`, `isWhitelisted(random)==false`, `isWhitelistAccess()==true`) but did not fetch
   its implementation bytecode. The verdict's LAC/RPC guard rests on that behavior. **Settle by:** reading
   the whitelist implementation and who may add addresses / flip `isActive`. Cost if wrong: if `isActive`
   can be made false by a non‑admin, or the whitelist can be made to return true cheaply, the LAC/RPC
   mint gate opens (still bounded by token acquisition cost — RPC pool is ~$4.90, LAC has none).

---

## Findings

**None.** Nothing examined satisfies all three of {unprivileged, live, cheap}. The reasoning that killed
each candidate is in `04-rebuttal-register.md`.

---

## Context (seen, but not findings — privileged, inert, or non‑exploitable)

- **Centralization / single governance point.** `admin` of the Comptroller and of *every* market, the
  oracle `owner`, and the owner of the four `CapyfiAggregatorV3` feeds are all the same address
  `0x6c15e4bc44cc5674b1d7956d0e9596d2e509ed24`, which is a **Gnosis Safe v1.4.1, threshold 4**. This
  entity can set collateral factors, add markets, swap price oracle, set fixed/feed prices for
  LAC/RPC/wMXN/wCOP/UXD, pause, and upgrade the LAC/RPC tokens and the whitelist. Total authority over
  user funds. Out of scope (privileged), but it is the deployment's largest real risk.
- **Admin can set a market price to a favorable constant** — `updateConfigFixedPrice` /
  `updateConfigPriceFeed` (onlyOwner). UXD is *already* a fixed `1e18` (feed = 0). Privileged.
- **Off‑chain price keeper** for the Capyfi feeds (operator `0x6a138bd6…`, plus authorized addresses).
  Controls LAC/RPC/wMXN/wCOP prices. Off‑chain trust component; see close of `01-resolved-system.md`.
- **No feed bounds set.** `CapyfiAggregatorV3.boundChecksEnabled` is unset on the live feeds, so even the
  optional sanity bounds are off.
- **First‑depositor / donation inflation** — mitigated: all 12 live markets are seeded (non‑zero
  `totalSupply`); with the standard `2e26`‑scale initial rate the donation needed to round a victim's
  mint to zero is many orders of magnitude larger than supply (see `04-rebuttal-register.md`). Would
  re‑open on a *new, unseeded* market — a future, privileged state.
- **Deprecated deployments, near‑inert:** caETH `0xbaa6…` (CF 0, mint paused, ~0.037 ETH) and caUXD
  `0x98ac…` (CF 0, mint+borrow paused, holds ~4,544 UXD as reserves). No collateral power, minimal/again
  paused. Noted; not targets.
- **LAC/RPC tokens are pausable** (`whenNotPaused` transfers). If the token owner pauses, the market's
  `doTransferIn/Out` reverts and collateral can't be liquidated — a liveness/bad‑debt lever held by a
  privileged party.

---

## Artifacts

- `01-resolved-system.md` — the full resolved trust graph (down + up), every contract read, proxy→impl
  resolution, live authority & configuration state, feed classification, integrity checks, off‑chain
  components.
- `02-entry-point-ledger.md` — selector inventory extracted from deployed bytecode, every entry point,
  guard, and disposition.
- `03-dependency-map.md` — state read/write edge list and the compositions / sequences / edge states
  examined.
- `04-rebuttal-register.md` — every attack candidate considered and the specific reason (with citation)
  it does not survive.
- `sources/` — verified source for every contract in the graph. `sources/feeds/` — oracle + feeds.
  `sources/tokens/` — LAC/RPC token impls. `data/bytecode/` — raw runtime bytecode + hashes.
  `scripts/` — the fetch/RPC/selector/state scripts used to produce every number here.
