#!/usr/bin/env python3
"""How many people are playing Football Manager 27 on Steam right now, as four Chinese characters (34715 -> 三万五千).
Prints nothing when Steam gives no answer. Usage: python3 fm_online.py"""
import json, sys, urllib.request
APP=4530370  # Football Manager 27; change it when he moves to the next edition
D="零一二三四五六七八九"
def four(n):
    n=int(n/1000+.5)*1000 if n>=10000 else int(n/100+.5)*100
    d=lambda k:"两" if k==2 else D[k]
    if n>=1000000: return None
    if n>=100000: return None if n%10000 and n//10000>19 else ("十"+D[n//10000%10]+"万人" if n//10000%10 else "整整十万")
    if n>=10000: return d(n//10000)+"万"+d(n//1000%10)+"千" if n//1000%10 else "整整"+d(n//10000)+"万"
    if n>=1000: return d(n//1000)+"千"+D[n//100%10]+"百" if n//100%10 else "整整"+d(n//1000)+"千"
    return None
if __name__=="__main__":
    if len(sys.argv)>1:
        for a in sys.argv[1:]: print(a,four(int(a)))
        sys.exit()
    try:
        u=f"https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid={APP}"
        n=json.load(urllib.request.urlopen(u,timeout=20))["response"]["player_count"]
        print(four(n) or "", n)
    except Exception as e: print("no answer:",e,file=sys.stderr)
