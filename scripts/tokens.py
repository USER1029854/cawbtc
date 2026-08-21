import sys, time
sys.path.insert(0,"scripts")
from rpc import call_decode
from eth_utils import to_checksum_address
COMPT="0x0b9af1fd73885ad52680a1aeaa7a3f17ac702afa"
time.sleep(2)
allm = call_decode(COMPT,"getAllMarkets()",["address[]"])
print("getAllMarkets:", allm)
print()
tokens = {
 "LAC":"0x0df3a853e4b604fc2ac0881e9dc92db27ff7f51b",
 "RPC":"0xed025a9fe4b30bcd68460bca42583090c2266468",
 "UXD":"0x0f6011f7dbc40c17ece894b1147f4ecfa712b600",
 "wARS":"0x0dc4f92879b7670e5f4e4e6e3c801d229129d90d",
 "wBRL":"0xd76f5faf6888e24d9f04bf92a0c8b921fe4390e0",
 "wMXN":"0x337e7456b420bd3481e7fa61fa9850343d610d34",
 "wCOP":"0x8a1d45e102e886510e891d2ec656a708991e2d76",
}
for name,addr in tokens.items():
    a=to_checksum_address(addr)
    nm = call_decode(a,"name()",["string"])
    sy = call_decode(a,"symbol()",["string"])
    dc = call_decode(a,"decimals()",["uint8"])
    ts = call_decode(a,"totalSupply()",["uint256"])
    ow = call_decode(a,"owner()",["address"])
    print(f"{name:5} {addr} name={nm} symbol={sy} dec={dc} totalSupply={ts} owner={ow}")
