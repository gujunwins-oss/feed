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
def digits(y):
    return "".join("零一二三四五六七八九"[int(c)] for c in "%03d" % y)[-3:]
def ethiopian(g):
    r = (g.toordinal() + 1721425 - 1723856) % 1461
    n = r % 365 + 365 * (r // 1460)
    return n // 30 + 1, n % 30 + 1
# Maya 260-day count: 20 day names (meanings: Smithsonian National Museum of the American Indian), numbers 1 to 13.
# Check values: 31 Dec 2026 = 5 Ak'b'al, 25 May 2026 = 6 Ak'b'al (sacredroad.org).
MAYA = "海水 大风 黑夜 渔网 羽蛇 死神 小鹿 种子 还债 小狗 纺线 道路 玉米 豹子 飞鸟 意志 智慧 石刀 打雷 太阳".split()
def maya(g):
    n = (g - date(2026, 12, 31)).days
    k = (4 + n) % 13 + 1
    return ("玛" + M[k] if k <= 10 else "玛雅") + MAYA[(2 + n) % 20]
def libs():
    try: import convertdate, lunardate, nepali_datetime
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "convertdate", "lunardate", "nepali-datetime"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def forms(g):
    out = {}
    def put(name, c, md): out[name] = c + M[md[0]] + day(md[1])
    put("埃塞", "埃", ethiopian(g))
    out["玛雅"] = maya(g)
    try:
        from convertdate import hebrew, islamic, persian
        for name, c, k in (("犹太", "犹", hebrew), ("伊朗", "朗", persian), ("回历", "回", islamic)):
            put(name, c, k.from_gregorian(g.year, g.month, g.day)[1:])
    except ImportError: pass
    try:
        import nepali_datetime
        n = nepali_datetime.date.from_datetime_date(g)
        put("尼泊尔", "尼", (n.month, n.day))
        if g.day == 1: out["尼泊尔年"] = "尼" + digits(n.year)
    except ImportError: pass
    # same month and day as ours, only the year differs: on the 1st of a month only
    if g.day == 1:
        out["泰国年"] = "泰" + digits(g.year + 543)
        out["民国年"] = "民" + digits(g.year - 1911)
        out["令和年"] = "令和" + digits(g.year - 2018)[-2:]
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
