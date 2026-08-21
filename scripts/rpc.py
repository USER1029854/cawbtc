import json, sys, time, urllib.parse, urllib.request
from eth_abi import decode as abi_decode, encode as abi_encode
from eth_utils import keccak, to_checksum_address

KEY = "R6PYYNEX4CNFAXX4YX3K8W4NXSBGGG4QGJ"
BASE = "https://api.etherscan.io/v2/api"

def _get(params):
    params = dict(params); params["apikey"] = KEY; params["chainid"]="1"
    url = BASE + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if attempt == 5: raise
            time.sleep(1.5*(attempt+1))

def selector(sig):
    return keccak(text=sig)[:4]

def eth_call(to, sig, argtypes=None, args=None, tag="latest"):
    data = "0x" + selector(sig).hex()
    if argtypes:
        data += abi_encode(argtypes, args).hex()
    r = _get({"module":"proxy","action":"eth_call","to":to,"data":data,"tag":tag})
    res = r.get("result")
    time.sleep(0.35)
    return res

def call_decode(to, sig, rettypes, argtypes=None, args=None, tag="latest"):
    res = eth_call(to, sig, argtypes, args, tag)
    if res is None or res == "0x" or (isinstance(res,str) and res.startswith("0x") and len(res)<=2):
        return None
    if not isinstance(res,str) or not res.startswith("0x"):
        return ("ERR", res)
    try:
        return abi_decode(rettypes, bytes.fromhex(res[2:]))
    except Exception as e:
        return ("DECODE_ERR", res, str(e))

def storage_at(addr, slot, tag="latest"):
    if isinstance(slot,int): slot = hex(slot)
    r = _get({"module":"proxy","action":"eth_getStorageAt","address":addr,"position":slot,"tag":tag})
    time.sleep(0.35)
    return r.get("result")

def get_balance_erc20(token, holder):
    return call_decode(token, "balanceOf(address)", ["uint256"], ["address"], [to_checksum_address(holder)])

if __name__ == "__main__":
    print("rpc helper ready")
    print("blockNumber:", _get({"module":"proxy","action":"eth_blockNumber"}).get("result"))
