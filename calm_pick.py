#!/usr/bin/env python3
"""Picks the item for grid21b.txt line 40 (放假记忆 and its kin), logs it and prints it.
Five kinds take turns; inside a kind a random line that was not shown for the longest time. Usage: python3 calm_pick.py [--dry]"""
import os, random, sys
from datetime import datetime
from zoneinfo import ZoneInfo
KINDS=["fm_inbox_bank.txt","game_sound_bank.txt","holiday_bank.txt","game_haven_bank.txt","loading_bank.txt"]
LOG="calm_log.txt"
seen=[l.rstrip("\n").split("|") for l in open(LOG,encoding="utf-8") if l.count("|")==2] if os.path.exists(LOG) else []
kind=KINDS[(KINDS.index(seen[-1][1])+1)%len(KINDS)] if seen and seen[-1][1] in KINDS else KINDS[0]
bank=[x.strip() for x in open(kind,encoding="utf-8") if len(x.strip())==4]
last={r[2]:i for i,r in enumerate(seen)}
fresh=[x for x in bank if x not in last]
item=random.choice(fresh) if fresh else random.choice(sorted(bank,key=lambda x:last[x])[:max(5,len(bank)//4)])
if "--dry" not in sys.argv:
    open(LOG,"a",encoding="utf-8").write(f"{datetime.now(ZoneInfo('Australia/Melbourne')):%Y-%m-%d %H:%M}|{kind}|{item}\n")
print(item)
