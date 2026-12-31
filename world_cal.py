#!/usr/bin/env python3
"""Today's date in other calendars, four characters each: calendar + month / day (埃四/廿二).
His wish of 31 Dec 2026. Month 11 = 冬, 12 = 腊, 13 = 闰. Usage: python3 world_cal.py [YYYY-MM-DD]"""
import os, subprocess, sys
from datetime import date, datetime, timedelta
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
HERE = os.path.dirname(os.path.abspath(__file__))
# Old Icelandic calendar. Winter: six months of 30 days that end the day before the first day of summer
# (Thursday 19 to 25 April). Check values: 3 Oct 2026 = 10 Haustmanudur, 23 Dec 2026 = 1 Morsugur.
WINTER = "屠宰 圣诞 吸脂 严霜 女人 独月".split()   # Gormanudur Ylir Morsugur Thorri Goa Einmanudur
def iceland(g):
    def summer(y):
        d = date(y, 4, 19)
        return d + timedelta((3 - d.weekday()) % 7)
    y = g.year if g < summer(g.year + 1) - timedelta(180) else g.year + 1
    w, s = summer(y) - timedelta(180), summer(y)
    if g < w: w, s = summer(y - 1) - timedelta(180), summer(y - 1)
    if g < s: i = (g - w).days; return WINTER[i // 30] + day(i % 30 + 1)
    i = (g - s).days
    if i < 90: return ("夏一", "夏二", "太阳")[i // 30] + day(i % 30 + 1)      # Harpa, Skerpla: meaning unknown; Solmanudur
    hay = summer(s.year + 1) - timedelta(270)
    if g < hay: return "冰岛加夜"                                             # the extra nights of midsummer
    i = (g - hay).days
    return ("干草", "双月", "秋天")[i // 30] + day(i % 30 + 1)                 # Heyannir, Tvimanudur, Haustmanudur
def rows(name):
    try: return [l.rstrip("\n").split("\t") for l in open(os.path.join(HERE, name), encoding="utf-8") if "\t" in l]
    except OSError: return []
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
    out["冰岛"] = iceland(g)
    # Tibetan (Phugpa), Burmese and Khmer dates to the end of 2036; month 13 = leap month
    for r in rows("world_cal_table.tsv"):
        if r[0] == g.isoformat():
            for name, c, i in (("西藏", "藏", 1), ("缅甸", "缅", 3), ("柬埔寨", "柬", 5)): put(name, c, (int(r[i]), int(r[i + 1])))
    if g.day == 1:
        for n, r in enumerate([r for r in rows("month_names.tsv") if int(r[0]) == g.month], 1): out[f"月名{n}"] = r[1]
    try:
        from convertdate import armenian, hebrew, islamic, julian, persian
        for name, c, k in (("犹太", "犹", hebrew), ("伊朗", "朗", persian), ("回历", "回", islamic), ("柏柏尔", "柏", julian), ("亚美尼亚", "亚", armenian)):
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
