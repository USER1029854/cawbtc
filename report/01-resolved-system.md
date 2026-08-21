# Resolved system — trust graph, live state, integrity

All values at block **25,800,215** (ts 1787275631). Source in `sources/`; raw bytecode in
`data/bytecode/`; the scripts that produced each number are in `scripts/` (`state.py`, `feeds.py`,
`compt.py`, `tokens.py`, `code2.py`, `final.py`).

## 1. Core protocol (downward graph)

| Role | Address | Kind | Code status |
|---|---|---|---|
| Comptroller (Unitroller proxy) | `0x0b9af1fd73885ad52680a1aeaa7a3f17ac702afa` | proxy | verified |
| → Comptroller implementation | `0x00dc4965916e03a734190fa382633657c71f867e` | logic | verified — canonical Compound V2 `Comptroller` (G7: COMP flywheel, `fixBadAccruals`/proposal 65 present) |
| Price oracle | `0xfba2712d3bbcf32c6e0178a21955b61fe1ff424a` | `ChainlinkPriceOracle` (Ownable2Step) | verified |
| Governance (admin/owner everywhere) | `0x6c15e4bc44cc5674b1d7956d0e9596d2e509ed24` | **Gnosis Safe v1.4.1, threshold 4** | on‑chain: `getThreshold()==4`, `VERSION()=="1.4.1"` |

### Markets (12) — all in `getAllMarkets()` (verified count = 12)

| Market | cToken | underlying | CF | reserveFactor | mint paused | borrow paused | whitelist |
|---|---|---|---:|---:|:--:|:--:|---|
| caWBTC | `0xda5928…12cd6` | WBTC `0x2260…c599` | 0.80 | 0.10 | no | no | none |
| caUSDC | `0xc3ad34…09c8f` | USDC `0xa0b8…eb48` | 0.85 | 0.15 | no | no | none |
| caUSDT | `0x0f864a…67362b` | USDT `0xdac1…1ec7` | 0.85 | 0.15 | no | no | none |
| caETH (active) | `0x37de57…4645c9` | native ETH | 0.80 | 0.10 | no | no | none |
| caETH (deprecated) | `0xbaa6bc…c46bfa` | native ETH | 0 | 1.00 | **yes** | — | — |
| caUXD | `0x98ac8a…fac9aa` | UXD `0x0f60…b600` | 0 | 1.00 | **yes** | **yes** | none |
| **caLAC** | `0x0568f6…f3f3b50` | LAC `0x0df3…f51b` | **0.60** | 0.50 | no | no | **`0x302a893b…` active** |
| **caRPC** | `0xf61159…344c32` | RPC `0xed02…6468` | **0.50** | 0.20 | no | no | **`0x302a893b…` active** |
| caWARS | `0xf80eee…658d7b` | wARS `0x0dc4…d90d` | 0 | 0.15 | no | no | none |
| caWBRL | `0x93d9dd…0987c8` | wBRL `0xd76f…90e0` | 0 | 0.10 | no | no | none |
| caWMXN | `0x59b802…6f9acc` | wMXN `0x337e…0d34` | 0 | — | no | no | none |
| caWCOP | `0xe9b369…cf8fdb` | wCOP `0x8a1d…2d76` | 0 | 0.10 | no | no | none |

Comptroller globals: `closeFactor` 0.50, `liquidationIncentive` 1.08, `pauseGuardian` = `0x0` (none),
all `borrowCaps` = 0 (unlimited). Every market `admin` = the Safe. Interest‑rate models are all
`JumpRateModelV2` (verified).

### Delegate implementations — one logic, ten deployments
Each CErc20 market is a `CErc20Delegator` (admin‑only `_setImplementation`, verified) pointing at its own
`CErc20Delegate` deployment. The ten delegate addresses fall into **two byte‑hashes that differ only in
the trailing CBOR metadata** (diff confined to bytes 15827–15858 of 15870, after the `a264 ipfs`
marker at 15817; executable body identical). Core source files are md5‑identical across all markets
(`CToken.sol` `4706bdd…`, `CErc20Delegate.sol` `3da7113…`, `CTokenInterfaces.sol` `a8a4014…`). The active
CEther shares the same `CToken.sol` core. **Conclusion: one audited codebase.** (`scripts/code2.py`.)

### Live cash reconciliation (getCash == underlying.balanceOf)
For CErc20, `getCashPrior()` *is* `underlying.balanceOf(this)`, so cash cannot silently diverge from the
token balance. Verified exact where readable: caWBTC `586,472,976` == balanceOf; caUSDT
`1,165,821,366,848` == balanceOf; caRPC `4.09015591e27` == balanceOf. No separate internal cash ledger to
skim. Liquid reserves available to borrow at snapshot: **USDC ~518,158 · USDT ~1,165,821 · WBTC ~5.86 ·
ETH ~1,114** (≈ $4–5M total).

## 2. Oracle — feed classification (the crux)

`getUnderlyingPrice(cToken)` returns `fixedPrice` if set, else scales `latestRoundData().answer` by
`10^(36 − feedDecimals − underlyingDecimals)`. **No `updatedAt`/`answeredInRound` check.** Per‑market
config read from `oracle.getConfig(cToken)` and each feed probed (`scripts/feeds.py`):

| Market | feed | class | owner | age at snapshot | CF |
|---|---|---|---|---:|---:|
| caWBTC | `0x45939657…e581` `WBTCPriceFeed` | **Compound composite** WBTC/BTC×BTC/USD, immutable | — | 0.1h | 0.80 |
| caUSDC | `0x8fffffd4…18f6` | **genuine Chainlink** USDC/USD | `0x21f7…73ca` (Chainlink) | 17.4h | 0.85 |
| caUSDT | `0x3e7d1eab…e32d` | **genuine Chainlink** USDT/USD | Chainlink | 6.0h | 0.85 |
| caETH | `0x5f4ec3df…8419` | **genuine Chainlink** ETH/USD (canonical) | Chainlink | 0.1h | 0.80 |
| caWARS | `0xe41cd2dc…0a1d` | **genuine Chainlink** ARS/USD | Chainlink | 7.8h | 0 |
| caWBRL | `0x3126e7f3…7df1` | **genuine Chainlink** BRL/USD | Chainlink | 12.8h | 0 |
| caUXD | (none) fixedPrice `1e18` | **admin constant $1** | Safe (oracle owner) | n/a | 0 |
| **caLAC** | `0xf3585f9d…e6d4` `CapyfiAggregatorV3` | **admin‑controlled** | Safe | 1.5h | **0.60** |
| **caRPC** | `0x5da9a0bc…5437` `CapyfiAggregatorV3` | **admin‑controlled** | Safe | **36.4h STALE** | **0.50** |
| caWMXN | `0x547136a1…4e15` `CapyfiAggregatorV3` | **admin‑controlled** | Safe | 1.5h | 0 |
| caWCOP | `0xfc63243b…6fa2` `CapyfiAggregatorV3` | **admin‑controlled** | Safe | 1.5h | 0 |

`CapyfiAggregatorV3.updateAnswer` is `onlyAuthorized` (owner **or** `authorizedAddresses[msg.sender]`) —
**no unprivileged price write.** `setBounds/toggleBoundsChecking/addAuthorizedAddress` are `onlyOwner`.
`WBTCPriceFeed` is immutable (constructor‑set feeds, no setters). Genuine Chainlink proxies are
Chainlink‑owned. **Net: no feed is writable by an unprivileged attacker.** The admin‑controlled feeds and
the fixed price are privileged levers (Context / Open‑question 1‑2).

## 3. Upward graph — who holds power over the target

- **Comptroller admin / every market admin / oracle owner / Capyfi‑feed owner** = Safe
  `0x6c15e4…ed24` (4‑of‑N). Can set CF, add/list markets, swap oracle, set prices, pause, and (via each
  delegator) swap market logic.
- **LAC token** `LaCoin` (UUPS proxy `0x0df3…f51b` → impl `0xd364…9ebe`): OZ ERC20 + Pausable + Permit +
  Votes; **no public mint** (fixed 10e9 supply minted in `initialize`); `owner` can upgrade & pause
  (`owner()` = `0x80c9…696d`).
- **RPC token** `RipioCoin` (Transparent proxy `0xed02…6468` → impl `0xc49d…d381`): OZ ERC20 +
  AccessControl; `mint` is **`MINTER_ROLE`‑gated** (not public); pausable.
- **Whitelist** `0x302a893b…` (ERC1967 proxy): gates `mint` on caLAC/caRPC. Behavior confirmed
  (`isActive()==true`, random not whitelisted). Implementation bytecode **not read** (Open question 3).
- **Off‑chain price keeper**: the `CapyfiAggregatorV3` feeds are updated by operator `0x6a138bd6…`
  (deployed them, called `transferOwnership`→Safe and `addAuthorizedAddress`). An authorized keeper key
  can set LAC/RPC/wMXN/wCOP prices between the Safe's actions. This is the off‑chain component in the
  trust path: **what decides the LAC/RPC price is a keeper, not a market.** Its compromise mis‑prices the
  admin‑controlled markets. No on‑chain bound constrains its answers (bounds disabled).

## 4. Integrity checks

- **Core vs canonical Compound V2:** CToken mint/redeem/borrow/repay/liquidate/seize, Comptroller
  `getHypotheticalAccountLiquidityInternal` / `liquidateCalculateSeizeTokens` / `*Allowed`, CErc20
  `doTransferIn` (balance‑delta ⇒ fee‑on‑transfer safe) / `doTransferOut` / `sweepToken` (admin, can't
  sweep underlying), CEther (`to.transfer`, 2300‑gas ⇒ no reentrancy) — all read and match canonical
  logic. The only injected code is the `_checkWhitelist(msg.sender)` modifier on `mintInternal` and the
  `_setWhitelist` admin setter (`CToken.sol` lines 386, 1032, 1186‑1190).
- **Etherscan verification** establishes source↔bytecode for every contract above (all `verified=True`).
- **Deployed‑bytecode dedup:** delegate logic identical across markets (§1); the two CEther deployments
  differ in size (29,372 vs 28,216) — expected (deprecated vs active build); the active one shares the
  audited `CToken` core.
- **No shared/altered OZ or AMM primitive in the value path** beyond standard OZ used by the oracle
  (Ownable2Step) and the LAC/RPC tokens (standard OZ upgradeable).

## 5. Nothing left unresolved in the value path
Every contract the target reads, calls, or trusts for value has been read as verified source and had its
live parameters queried, except the **whitelist implementation** (behavior confirmed, bytecode unread —
Open question 3) and the **off‑chain keeper** (no bytecode; characterized above).
