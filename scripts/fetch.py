import json, os, sys, time, urllib.parse, urllib.request

KEY = "R6PYYNEX4CNFAXX4YX3K8W4NXSBGGG4QGJ"
BASE = "https://api.etherscan.io/v2/api"

def call(params):
    params = dict(params); params["apikey"] = KEY
    url = BASE + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if attempt == 4: raise
            time.sleep(2*(attempt+1))

def getsource(chainid, addr):
    return call({"chainid":chainid,"module":"contract","action":"getsourcecode","address":addr})

def save_source(chainid, addr, outdir):
    r = getsource(chainid, addr)
    if r.get("status") != "1":
        print(f"  FAIL {addr}: {r.get('message')} / {r.get('result')}")
        return None
    res = r["result"][0]
    name = res.get("ContractName") or "unknown"
    src = res.get("SourceCode","")
    os.makedirs(outdir, exist_ok=True)
    meta = {k:res.get(k) for k in ["ContractName","CompilerVersion","OptimizationUsed","Runs","Implementation","Proxy","EVMVersion","ConstructorArguments","LicenseType"]}
    with open(os.path.join(outdir, f"{addr}_meta.json"),"w") as f: json.dump(meta,f,indent=2)
    # source may be JSON (multi-file) or plain
    verified = bool(src.strip())
    if src.startswith("{{"):
        try:
            j = json.loads(src[1:-1])
            for path, obj in j.get("sources",{}).items():
                p = os.path.join(outdir, addr + "__" + path.replace("/","__"))
                os.makedirs(os.path.dirname(p), exist_ok=True) if "/" in p else None
                with open(p,"w") as f: f.write(obj.get("content",""))
        except Exception as e:
            with open(os.path.join(outdir,f"{addr}_raw.txt"),"w") as f: f.write(src)
    elif src.startswith("{"):
        try:
            j = json.loads(src)
            for path, obj in j.get("sources",{}).items():
                p = os.path.join(outdir, addr + "__" + path.replace("/","__"))
                with open(p,"w") as f: f.write(obj.get("content",""))
        except Exception:
            with open(os.path.join(outdir,f"{addr}_raw.txt"),"w") as f: f.write(src)
    else:
        with open(os.path.join(outdir,f"{addr}_{name}.sol"),"w") as f: f.write(src)
    print(f"  OK {addr} name={name} verified={verified} proxy={res.get('Proxy')} impl={res.get('Implementation')}")
    return {"name":name,"verified":verified,"impl":res.get("Implementation"),"proxy":res.get("Proxy")}

if __name__ == "__main__":
    chainid = int(sys.argv[1]); addr = sys.argv[2]; outdir = sys.argv[3] if len(sys.argv)>3 else "sources"
    save_source(chainid, addr, outdir)
