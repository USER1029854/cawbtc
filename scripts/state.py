import sys, json, time
sys.path.insert(0,"scripts")
from rpc import call_decode, eth_call, storage_at
from eth_utils import to_checksum_address

COMPT="0x0b9af1fd73885ad52680a1aeaa7a3f17ac702afa"
ORACLE="0xfba2712d3bbcf32c6e0178a21955b61fe1ff424a"

markets = {
 "caWBTC":("0xda5928d59ece82808af2cbbe4f2872fea8e12cd6","WBTC","0x2260fac5e5542a773aa44fbcfedf7c193bc2c599"),
 "caUSDC":("0xc3ad34de18b59a24bd0877e454fb924181f09c8f","USDC","0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"),
 "caUSDT":("0x0f864a3e50d1070adde5100fd848446c0567362b","USDT","0xdac17f958d2ee523a2206206994597c13d831ec7"),
 "caETH_a":("0xbaa6bc4e24686d710b9318b49b0bb16ec7c46bfa","ETH","0x0000000000000000000000000000000000000000"),
 "caETH_b":("0x37de57183491fa9745d8fa5dcd950f0c3a4645c9","ETH","0x0000000000000000000000000000000000000000"),
 "caUXD":("0x98ac8ac56d833bd69d34f909ac15226772fac9aa","UXD","0x0f6011f7dbc40c17ece894b1147f4ecfa712b600"),
 "caLAC":("0x0568f6cb5a0e84faca107d02f81ddeb1803f3b50","LAC","0x0df3a853e4b604fc2ac0881e9dc92db27ff7f51b"),
 "caRPC":("0xf61159b4a0ee5b1615c9afb3da38111043344c32","RPC","0xed025a9fe4b30bcd68460bca42583090c2266468"),
 "caWARS":("0xf80eeec09f417fa7fcc4a848ef03af9df2658d7b","wARS","0x0dc4f92879b7670e5f4e4e6e3c801d229129d90d"),
 "caWBRL":("0x93d9ddeebf3b5dbf7d7dfc04d3804ce5450987c8","wBRL","0xd76f5faf6888e24d9f04bf92a0c8b921fe4390e0"),
 "caWMXN":("0x59b8022f431c7f00ef4894895c2f6bb1986f9acc","wMXN","0x337e7456b420bd3481e7fa61fa9850343d610d34"),
 "caWCOP":("0xe9b369ee5a75a71d2981e5fcb4b5011293cf8fdb","wCOP","0x8a1d45e102e886510e891d2ec656a708991e2d76"),
}

print("=== COMPTROLLER ===")
for name,sig,ret in [
  ("admin","admin()",["address"]),
  ("comptrollerImplementation","comptrollerImplementation()",["address"]),
  ("oracle","oracle()",["address"]),
  ("pauseGuardian","pauseGuardian()",["address"]),
  ("closeFactorMantissa","closeFactorMantissa()",["uint256"]),
  ("liquidationIncentiveMantissa","liquidationIncentiveMantissa()",["uint256"]),
  ("borrowGuardianPaused (glob)","_borrowGuardianPaused()",["bool"]),
]:
    r = call_decode(COMPT, sig, ret)
    print(f"  {name}: {r}")

print("\n=== ORACLE owner ===")
print("  owner:", call_decode(ORACLE,"owner()",["address"]))
print("  pendingOwner:", call_decode(ORACLE,"pendingOwner()",["address"]))

print("\n=== PER-MARKET ===")
for name,(addr,uname,uaddr) in markets.items():
    print(f"\n--- {name} {addr} underlying={uname} {uaddr} ---")
    cfg = call_decode(ORACLE,"getConfig(address)",["(uint8,address,uint256)"],["address"],[to_checksum_address(addr)])
    print("  oracle.getConfig (dec,feed,fixed):", cfg)
    price = call_decode(ORACLE,"getUnderlyingPrice(address)",["uint256"],["address"],[to_checksum_address(addr)])
    print("  getUnderlyingPrice:", price)
    er = call_decode(addr,"exchangeRateStored()",["uint256"])
    ts = call_decode(addr,"totalSupply()",["uint256"])
    cash= call_decode(addr,"getCash()",["uint256"])
    tb  = call_decode(addr,"totalBorrows()",["uint256"])
    tr  = call_decode(addr,"totalReserves()",["uint256"])
    rf  = call_decode(addr,"reserveFactorMantissa()",["uint256"])
    adm = call_decode(addr,"admin()",["address"])
    dec = call_decode(addr,"decimals()",["uint8"])
    print(f"  exchRate={er} totalSupply={ts} cash={cash} borrows={tb} reserves={tr}")
    print(f"  reserveFactor={rf} admin={adm} decimals={dec}")
