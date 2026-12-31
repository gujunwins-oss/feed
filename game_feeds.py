#!/usr/bin/env python3
"""Newest PC game stories straight from the sites' own lists, last 7 days, newest first. Usage: python3 game_feeds.py [days]"""
import html, re, subprocess, sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
FEEDS=["https://turnbasedlovers.com/feed/","https://www.eurogamer.net/feed","https://www.rockpapershotgun.com/feed","https://www.pcgamer.com/rss/","https://www.gamespot.com/feeds/news/"]
DAYS=float(sys.argv[1]) if len(sys.argv)>1 else 7
SKIP=re.compile(r"GTA|Grand Theft|PlayStation|PS5|Xbox|Switch|Nintendo|Pok[eé]mon|Fortnite|lawsuit|layoff|laid off|hardware|laptop|webcam|monitor|headset|GPU|best .* deals|Wordle|crossword",re.I)
now=datetime.now(timezone.utc); out=[]
for u in FEEDS:
    x=subprocess.run(["curl","-sL","-m","25","-A","Mozilla/5.0",u],capture_output=True,text=True,errors="ignore").stdout
    n=0
    for it in re.findall(r"<item\b.*?</item>",x,re.S):
        f=lambda t:(re.search(rf"<{t}[^>]*>(.*?)</{t}>",it,re.S) or ["",""])[1]
        clean=lambda s:re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",html.unescape(re.sub(r"<!\[CDATA\[|\]\]>","",s)))).strip()
        try: age=(now-parsedate_to_datetime(f("pubDate").strip())).total_seconds()/86400
        except Exception: continue
        t=clean(f("title"))
        if age<=DAYS and not SKIP.search(t): n+=1; out.append((age,t,clean(f("description"))[:180],clean(f("link"))))
    print("#",u,n,"stories" if x else "NO ANSWER")
for a,t,d,l in sorted(out): print(f"{a:.1f}d | {t} | {d} | {l}")
