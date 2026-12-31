# Prints the newest videos of the three channels he follows: channel|published UTC|title|first 300 characters of the description
import subprocess,re,html
C=[("听风","UC-L2zL9sfddzIuM3ylVZ4Xg"),("阿星","UCT6k1jUhPL_d9GnCGNegi8A"),("疯猫","UC4P8jsqloj9e6eYCLz0yr7Q")]
for n,c in C:
    r=subprocess.run(["curl","-sL","-m","30","https://www.youtube.com/feeds/videos.xml?channel_id="+c],capture_output=True).stdout.decode("utf8","ignore")
    es=r.split("<entry>")[1:]
    if not es: print(n+"|UNREADABLE")
    for e in es:
        t=re.search(r"<title>(.*?)<",e); p=re.search(r"<published>(.*?)<",e); d=re.search(r"<media:description>(.*?)</media:description>",e,re.S)
        print("|".join([n,p[1][:16] if p else "",html.unescape(t[1]) if t else "",html.unescape(d[1])[:300].replace("\n"," ") if d else ""]))
