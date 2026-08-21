import sys, time
sys.path.insert(0,"scripts")
from rpc import call_decode, eth_call, get_balance_erc20
from eth_utils import to_checksum_address
markets = {
 "caWBTC":("0xda5928d59ece82808af2cbbe4f2872fea8e12cd6","0x2260fac5e5542a773aa44fbcfedf7c193bc2c599",8),
 "caUSDC":("0xc3ad34de18b59a24bd0877e454fb924181f09c8f","0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",6),
 "caUSDT":("0x0f864a3e50d1070adde5100fd848446c0567362b","0xdac17f958d2ee523a2206206994597c13d831ec7",6),
 "caLAC":("0x0568f6cb5a0e84faca107d02f81ddeb1803f3b50","0x0df3a853e4b604fc2ac0881e9dc92db27ff7f51b",18),
 "caRPC":("0xf61159b4a0ee5b1615c9afb3da38111043344c32","0xed025a9fe4b30bcd68460bca42583090c2266468",18),
 "caWMXN":("0x59b8022f431c7f00ef4894895c2f6bb1986f9acc","0x337e7456b420bd3481e7fa61fa9850343d610d34",18),
 "caWCOP":("0xe9b369ee5a75a71d2981e5fcb4b5011293cf8fdb","0x8a1d45e102e886510e891d2ec656a708991e2d76",18),
 "caUXD":("0x98ac8ac56d833bd69d34f909ac15226772fac9aa","0x0f6011f7dbc40c17ece894b1147f4ecfa712b600",18),
 "caETH_dep":("0xbaa6bc4e24686d710b9318b49b0bb16ec7c46bfa",None,18),
}
# confirm 69ab3250 on caWBTC
print("0x69ab3250 on caWBTC ->", eth_call("0xda5928d59ece82808af2cbbe4f2872fea8e12cd6","",None,None))
r=eth_call("0xda5928d59ece82808af2cbbe4f2872fea8e12cd6","NO_ERROR()")
print("NO_ERROR() on caWBTC ->", r)
print()
irms={}
for name,(m,u,dec) in markets.items():
    wl = call_decode(m,"whitelist()",["address"])
    irm= call_decode(m,"interestRateModel()",["address"])
    cash=call_decode(m,"getCash()",["uint256"])
    if u:
        bal=get_balance_erc20(u, m)
        match = (bal and cash and bal[0]==cash[0])
        print(f"{name:10} whitelist={wl[0] if wl else None} irm={irm[0] if irm else None}")
        print(f"           getCash={cash[0] if cash else None} underlying.balanceOf={bal[0] if bal else None} match={match}")
    else:
        print(f"{name:10} whitelist={wl[0] if wl else None} irm={irm[0] if irm else None} getCash={cash[0] if cash else None} (native ETH)")
    if irm: irms[irm[0]]=irms.get(irm[0],0)+1
print("\nDistinct IRMs:", irms)
