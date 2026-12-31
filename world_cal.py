#!/usr/bin/env python3
"""Today's date in other calendars, four characters each: calendar + month / day (埃四/廿二).
His wish of 31 Dec 2026. Month 11 = 冬, 12 = 腊, 13 = 闰. Usage: python3 world_cal.py [YYYY-MM-DD]"""
import subprocess, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo
M = " 一二三四五六七八九十冬腊闰"
N = "十一二三四五六七八九"
def day(d):
    if d == 10: return "初十"
    if d in (20, 30): return {20: "二十", 30: "三十"}[d]
    return ("初", "十", "廿", "卅")[d // 10] + N[d % 10]
def ethiopian(g):
    r = (g.toordinal() + 1721425 - 1723856) % 1461
    n = r % 365 + 365 * (r // 1460)
    return n // 30 + 1, n % 30 + 1
def libs():
    try: import convertdate, lunardate
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "convertdate", "lunardate"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def forms(g):
    out = {}
    def put(name, c, md): out[name] = c + M[md[0]] + day(md[1])
    put("埃塞", "埃", ethiopian(g))
    try:
        from convertdate import hebrew, islamic, persian
        for name, c, k in (("犹太", "犹", hebrew), ("波斯", "波", persian), ("回历", "回", islamic)):
            put(name, c, k.from_gregorian(g.year, g.month, g.day)[1:])
    except ImportError: pass
    try:
        from lunardate import LunarDate
        l = getattr(LunarDate, "from_solar_date", None) or LunarDate.fromSolarDate
        l = l(g.year, g.month, g.day)
        m = "正" if l.month == 1 else M[l.month]
        out["农历"] = ("闰" + m if l.isLeapMonth else m + "月") + day(l.day)
    except ImportError: pass
    return out
if __name__ == "__main__":
    libs()
    g = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now(ZoneInfo("Australia/Sydney")).date()
    for k, v in forms(g).items(): print(k, v)
