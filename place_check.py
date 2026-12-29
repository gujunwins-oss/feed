#!/usr/bin/env python3
"""Check a possible retirement place: python3 place_check.py 'English name' CC   -> climate of 5 years and PASS or FAIL.
Climate: Open-Meteo archive (ERA5). Countries: World Bank political stability score 2025 of 70 or more AND UNDP HDI 2025 of 0.850 or more."""
import json,sys,urllib.parse,urllib.request
STABLE={'NZ':86.31,'UY':88.39,'JP':87.66,'CH':85.22,'MT':83.76,'SI':80.98,'CA':79.80,'AU':79.29,'IE':78.71,'PT':77.91,'HR':77.59,'IT':73.61,'GB':70.68,'GR':70.46}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60))
en,cc=sys.argv[1],sys.argv[2]
if cc not in STABLE: sys.exit('FAIL country not on the list')
g=get('https://geocoding-api.open-meteo.com/v1/search?count=10&name='+urllib.parse.quote(en)+'&countryCode='+cc)['results']
x=max(g,key=lambda r:(r['name'].lower()==en.lower(),r.get('population') or 0))
d=get(f"https://archive-api.open-meteo.com/v1/archive?latitude={x['latitude']}&longitude={x['longitude']}&start_date=2021-01-01&end_date=2025-12-31&daily=temperature_2m_mean,temperature_2m_max&timezone=auto")['daily']
m={}
for t,v in zip(d['time'],d['temperature_2m_mean']):
    if v is not None: m.setdefault(t[5:7],[]).append(v)
mm=[sum(v)/len(v) for v in m.values()]; lo,hi=min(mm),max(mm); hot=sum((v or 0)>=35 for v in d['temperature_2m_max'])/5
print(x['name'],x.get('admin1'),cc,round(lo,1),round(hi,1),round(hot,1),'PASS' if lo>=9 and hi<=26 and hot<=10 else 'FAIL')
