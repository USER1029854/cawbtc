# Deliverable index / map

| File | What it contains |
|---|---|
| `README.md` | Executive summary, premise correction, ranked open questions, verdict, context. |
| `01-resolved-system.md` | Resolved trust graph (down+up), live authority & config state, feed classification, integrity checks, off‑chain components. |
| `02-entry-point-ledger.md` | Selector inventory from deployed bytecode (market 57, comptroller 80), guards, dispositions. |
| `03-dependency-map.md` | State writer/reader edge list; compositions, sequences, edge states walked. |
| `04-rebuttal-register.md` | Every attack candidate (R‑1…R‑11) and the cited guard that kills it; adversarial synthesis. |
| `sources/` | Verified source of every contract in the graph (core, comptroller, oracle). |
| `sources/feeds/` | Oracle + all price feeds (`CapyfiAggregatorV3`, `WBTCPriceFeed`) + whitelist proxy. |
| `sources/tokens/` | LAC (`LaCoin`) and RPC (`RipioCoin`) token implementations. |
| `sources/irm/` | Interest‑rate models (`JumpRateModelV2`). |
| `data/bytecode/` | Raw runtime bytecode + `hashes.json` for impls/markets. |
| `scripts/` | `fetch.py`, `rpc.py`, `state.py`, `feeds.py`, `compt.py`, `tokens.py`, `code2.py`, `selext.py`, `final.py` — reproduce every number. |

**Contracts, at a glance:**
```
Unitroller 0x0b9af1…02afa ── impl ─▶ Comptroller 0x00dc49…f867e   (canonical Compound V2 G7)
      │ oracle
      ▼
ChainlinkPriceOracle 0xfba271…f424a  owner=Safe
      ├─ WBTC  ▶ WBTCPriceFeed 0x459396…e581 (Chainlink WBTC/BTC × BTC/USD, immutable)
      ├─ USDC/USDT/ETH/ARS/BRL ▶ genuine Chainlink (owner 0x21f7…73ca)
      ├─ UXD   ▶ fixedPrice 1e18 (admin constant)
      └─ LAC/RPC/wMXN/wCOP ▶ CapyfiAggregatorV3 (owner=Safe, keeper 0x6a138b…)  ← admin‑controlled
12 markets = CErc20Delegator ▶ CErc20Delegate (1 logic, 10 deploys) + 2× CEther
Governance: Gnosis Safe v1.4.1 threshold 4  0x6c15e4…ed24  (admin of all + oracle owner + feed owner)
Mint gate on caLAC/caRPC: Whitelist 0x302a89…ce54e (isActive=true)
```
