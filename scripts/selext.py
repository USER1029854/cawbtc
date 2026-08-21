import sys, json
# Extract 4-byte selectors from runtime bytecode dispatcher (PUSH4 ... EQ pattern)
def extract(hexcode):
    code = bytes.fromhex(hexcode[2:] if hexcode.startswith("0x") else hexcode)
    sels=set()
    i=0
    n=len(code)
    while i < n:
        op=code[i]
        # PUSH4 = 0x63
        if op==0x63 and i+5<=n:
            sel=code[i+1:i+5].hex()
            # next opcode often EQ(0x14) or DUP/PUSH; collect PUSH4 constants that look like selectors
            sels.add(sel)
            i+=5
            continue
        # skip push data
        if 0x60<=op<=0x7f:
            i += op-0x5f+1
            continue
        i+=1
    return sels

code=open(sys.argv[1]).read().strip()
sels=extract(code)
# filter obvious non-selectors: keep all, but sort
print(f"PUSH4 constants found: {len(sels)}")
for s in sorted(sels): print(s)
