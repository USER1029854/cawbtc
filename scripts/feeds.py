import sys, time
sys.path.insert(0,"scripts")
from rpc import call_decode, eth_call, _get
from eth_utils import to_checksum_address

# current block timestamp
bn = _get({"module":"proxy","action":"eth_blockNumber"})["result"]
blk = _get({"module":"proxy","action":"eth_getBlockByNumber","tag":bn,"boolean":"false"})
now = int(blk["result"]["timestamp"],16)
print("block", int(bn,16), "timestamp", now)

feeds = {
 "WBTC":"0x45939657d1ca34a8fa39a924b71d28fe8431e581",
 "USDC":"0x8fffffd4afb6115b954bd326cbe7b4ba576818f6",
 "USDT":"0x3e7d1eab13ad0104d2750b8863b489d65364e32d",
 "ETH":"0x5f4ec3df9cbd43714fe2740f5e3616155c5b8419",
 "LAC":"0xf3585f9d9a671e630055ce0c436aa214954ce6d4",
 "RPC":"0x5da9a0bc9342b801640366e61592ee50e0285437",
 "wARS":"0xe41cd2dcc63eb63a9d9e62f2a3d9b49e6d0c0a1d",
 "wBRL":"0x3126e7f38d5f60f4e2b6ec3511c7bdbd79317df1",
 "wMXN":"0x547136a1cdbdb0eb20994e9fca169724aeee4e15",
 "wCOP":"0xfc63243b7ece266bf8a1cf7806749f7bb0cd6fa2",
}
for name,feed in feeds.items():
    print(f"\n=== {name} feed {feed} ===")
    dec = call_decode(feed,"decimals()",["uint8"])
    desc= call_decode(feed,"description()",["string"])
    ver = call_decode(feed,"version()",["uint256"])
    lrd = call_decode(feed,"latestRoundData()",["uint80","int256","uint256","uint256","uint80"])
    agg = call_decode(feed,"aggregator()",["address"])
    own = call_decode(feed,"owner()",["address"])
    print(f"  decimals={dec} version={ver} desc={desc}")
    print(f"  aggregator={agg} owner={own}")
    if lrd and not (isinstance(lrd,tuple) and lrd and lrd[0] in ('ERR','DECODE_ERR')):
        rid, ans, started, updated, air = lrd
        age = now - updated
        print(f"  latestRoundData: answer={ans} updatedAt={updated} age={age}s ({age/3600:.1f}h) roundId={rid} answeredInRound={air}")
    else:
        print(f"  latestRoundData: {lrd}")
