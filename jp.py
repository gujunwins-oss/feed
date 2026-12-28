#!/usr/bin/env python3
"""Last step of every run: writes the watch files in Japanese kanji.
Reads grid21.txt, grid21b.txt, corner8_cn.txt (Simplified Chinese, never changed here)
Writes pair21.txt, pair21b.txt, corner8.txt. Usage: python3 jp.py"""
import os, sys, subprocess
T=[1,3,2,34,4,5,6,16,7,17,11,12,13,14,15,24,9,19,28,38,21,23,22,25,26,36,8,18,10,20,32,35,33,31,30,40,27,37,29,39]
B=[1,2,3,32,4,5,11,12,13,15,25,21,24,23,31,22,33,34,14,30,6,16,7,17,8,18,10,20,9,19,28,29,26,27,36,40,35,39,37,38]
# source character -> form to show, whatever the converter says
FIX={"吃":"吃","娱":"娯","闲":"閑","朵":"朶","溉":"漑"}
def ok(c):
    try: c.encode("euc_jis_2004"); return True
    except UnicodeEncodeError: return False
def table():
    return dict(l.rstrip("\n").split("\t") for l in open("jp_map.tsv",encoding="utf-8") if "\t" in l)
def converter():
    try: import opencc
    except ImportError:
        subprocess.run([sys.executable,"-m","pip","install","-q","--break-system-packages","opencc-python-reimplemented"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        import opencc
        a,b=opencc.OpenCC("s2t"),opencc.OpenCC("t2jp")
        return lambda s:b.convert(a.convert(s))
    except Exception:
        m=table(); return lambda s:"".join(m.get(c,c) for c in s)
conv=converter()
def jp(s):
    r=conv(s)
    if len(r)!=len(s): m=table(); r="".join(m.get(c,c) for c in s)
    return "".join(FIX.get(a,b) for a,b in zip(s,r))
def main():
    lost=[]
    def write(dst,lines):
        out=[jp(x) for x in lines]
        assert all(len(x)==4 for x in out)
        for x,y in zip(lines,out):
            lost.extend((x,c) for c in y if not ok(c))
            if x!=y: print(x,"->",y)
        open(dst,"w",encoding="utf-8").write("\n".join(out)+"\n")
    for src,dst,o in (("grid21.txt","pair21.txt",T),("grid21b.txt","pair21b.txt",B)):
        L=open(src,encoding="utf-8").read().split()
        assert len(L)==40 and sorted(o)==list(range(1,41))
        write(dst,[L[i-1] for i in o])
    L=open("corner8_cn.txt",encoding="utf-8").read().split(); assert len(L)==2
    write("corner8.txt",L)
    print("NOT IN JAPANESE FONT:",lost or "none")
if __name__=="__main__": main()
