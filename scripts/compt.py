import sys
sys.path.insert(0,"scripts")
from rpc import call_decode
from eth_utils import to_checksum_address
COMPT="0x0b9af1fd73885ad52680a1aeaa7a3f17ac702afa"
markets = {
 "caWBTC":"0xda5928d59ece82808af2cbbe4f2872fea8e12cd6",
 "caUSDC":"0xc3ad34de18b59a24bd0877e454fb924181f09c8f",
 "caUSDT":"0x0f864a3e50d1070adde5100fd848446c0567362b",
 "caETH_a":"0xbaa6bc4e24686d710b9318b49b0bb16ec7c46bfa",
 "caETH_b":"0x37de57183491fa9745d8fa5dcd950f0c3a4645c9",
 "caUXD":"0x98ac8ac56d833bd69d34f909ac15226772fac9aa",
 "caLAC":"0x0568f6cb5a0e84faca107d02f81ddeb1803f3b50",
 "caRPC":"0xf61159b4a0ee5b1615c9afb3da38111043344c32",
 "caWARS":"0xf80eeec09f417fa7fcc4a848ef03af9df2658d7b",
 "caWBRL":"0x93d9ddeebf3b5dbf7d7dfc04d3804ce5450987c8",
 "caWMXN":"0x59b8022f431c7f00ef4894895c2f6bb1986f9acc",
 "caWCOP":"0xe9b369ee5a75a71d2981e5fcb4b5011293cf8fdb",
}
# also enumerate getAllMarkets
allm = call_decode(COMPT,"getAllMarkets()",["address[]"])
print("getAllMarkets count:", len(allm[0]) if allm else None)
if allm:
    for a in allm[0]: print("   ", a)
print()
for name,addr in markets.items():
    a=to_checksum_address(addr)
    mkt = call_decode(COMPT,"markets(address)",["bool","uint256","bool"],["address"],[a])
    bcap= call_decode(COMPT,"borrowCaps(address)",["uint256"],["address"],[a])
    mp  = call_decode(COMPT,"mintGuardianPaused(address)",["bool"],["address"],[a])
    bp  = call_decode(COMPT,"borrowGuardianPaused(address)",["bool"],["address"],[a])
    # market struct: isListed, collateralFactorMantissa, isComped
    print(f"{name:8} listed/CF/comped={mkt} borrowCap={bcap} mintPaused={mp} borrowPaused={bp}")
