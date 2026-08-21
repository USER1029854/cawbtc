import sys, hashlib, time
sys.path.insert(0,"scripts")
from rpc import _get
def code(addr):
    r=_get({"module":"proxy","action":"eth_getCode","address":addr,"tag":"latest"})
    time.sleep(0.3)
    return r.get("result","")
targets = {
 # delegate impls
 "impl_WBTC":"0x078e5ebedf3673db02c771f5b55ef59ef2d39a44",
 "impl_USDT":"0xfb6396ee2c0705d594403ac25a1c59fe47404788",
 "impl_UXD":"0x289633cc50de56da9ab64cc220f5a19f6a5a92fe",
 "impl_WARS":"0xeb9073a6d96d405123d4aa5c26657c54f90474f0",
 "impl_WBRL":"0x893e1bb81f40394fef57f389e14d3a281d2d684d",
 "impl_WMXN":"0x6eb6655a86a28418052350223b5d21507864d482",
 "impl_WCOP":"0xd13ea01f7158a2029d011effb1fd034571380bc6",
 "impl_USDC":"0x0f1adffffd84749e816066348d4c1256d285965f",
 "impl_LAC":"0x94827c11cab0b47fa79d2e9ae9c59a409fc961a6",
 "impl_RPC":"0x435edcc0a72a8ee9ca9f9f8c17552acc5abb0a36",
 # CEther markets
 "cEther_a":"0xbaa6bc4e24686d710b9318b49b0bb16ec7c46bfa",
 "cEther_b":"0x37de57183491fa9745d8fa5dcd950f0c3a4645c9",
}
hashes={}
for name,addr in targets.items():
    c=code(addr)
    h=hashlib.sha256(bytes.fromhex(c[2:] if c.startswith('0x') else c)).hexdigest()
    hashes[name]=(h,len(c))
    print(f"{name:10} {addr} len={len(c):6} sha256={h[:20]}")
print("\n=== unique delegate-impl hashes ===")
from collections import Counter
delh=[hashes[k][0] for k in hashes if k.startswith('impl_')]
for h,n in Counter(delh).items(): print(f"  {h[:24]} x{n}")
print("=== unique CEther hashes ===")
ceh=[hashes[k][0] for k in hashes if k.startswith('cEther')]
for h,n in Counter(ceh).items(): print(f"  {h[:24]} x{n}")
