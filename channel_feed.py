# All three channels: prints ONLY videos due in this run (rule of 1 Jan 2027). Published 05:00-17:59 Melbourne -> due that evening, runs 18-21;
# published 18:00-04:59 -> due next morning, runs 5-9. Otherwise "<channel>|NONE DUE". Optional argument: a Melbourne time, 2027-01-01T18:23, for tests.
# Prints the newest videos of the three channels he follows: channel|published UTC|title|first 300 characters of the description
import subprocess,re,html,sys
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
M=ZoneInfo("Australia/Melbourne")
now=datetime.fromisoformat(sys.argv[1]).replace(tzinfo=M) if len(sys.argv)>1 else datetime.now(M)
def at(d,h): return datetime(d.year,d.month,d.day,h,tzinfo=M)
def due(pub):
    if 5<=now.hour<=9: a,b=at(now-timedelta(days=1),18),at(now,5)
    elif 18<=now.hour<=21: a,b=at(now,5),at(now,18)
    else: return False
    return a<=datetime.fromisoformat(pub).astimezone(M)<b
C=[("听风","UC-L2zL9sfddzIuM3ylVZ4Xg"),("阿星","UCT6k1jUhPL_d9GnCGNegi8A"),("疯猫","UC4P8jsqloj9e6eYCLz0yr7Q")]
# 听风 first from his own album on 蜻蜓FM (earlier than YouTube on 11 of the 15 titles compared on 1 Jan 2027, at most about 2 hours later on the rest); YouTube only when that page cannot be read.
def qingting():
    r=subprocess.run(["curl","-sL","-m","30","-A","Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)","https://m.qingting.fm/vchannels/484466/"],capture_output=True).stdout.decode("utf8","ignore")
    return re.findall(r'"programId":\d+,"title":"((?:[^"\\]|\\.)*)","duration":\d+,"updateTime":"([0-9T:-]+)',r)
for n,c in C:
    if n=="听风":
        q=qingting()
        if q:
            k=[(t,u) for t,u in dict.fromkeys(q) if due(u+"+00:00")]
            for t,u in k: print("|".join([n,u[:16],t,"蜻蜓FM"]))
            if not k: print(n+"|NONE DUE")
            continue
    r=subprocess.run(["curl","-sL","-m","30","https://www.youtube.com/feeds/videos.xml?channel_id="+c],capture_output=True).stdout.decode("utf8","ignore")
    es=r.split("<entry>")[1:]
    if not es: print(n+"|UNREADABLE")
    shown=0
    for e in es:
        t=re.search(r"<title>(.*?)<",e); p=re.search(r"<published>(.*?)<",e); d=re.search(r"<media:description>(.*?)</media:description>",e,re.S)
        if not (p and due(p[1])): continue
        shown+=1
        print("|".join([n,p[1][:16] if p else "",html.unescape(t[1]) if t else "",html.unescape(d[1])[:300].replace("\n"," ") if d else ""]))
    if es and not shown: print(n+"|NONE DUE")
