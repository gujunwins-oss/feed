#!/usr/bin/env python3
"""Check a possible retirement place: python3 place_check.py 'English name' CC   -> climate of 5 years and PASS or FAIL.
Climate: Open-Meteo archive (ERA5). Countries: World Bank political stability score 2025 of 50 or more and at most 12 murders a year per 100,000 people (World Bank/UNODC, latest year); the caller also checks smartraveller.gov.au (level 1 or 2)."""
import json,sys,urllib.parse,urllib.request
STABLE={'TW': 83.1, 'AD': 93.0, 'AE': 80.1, 'AG': 86.8, 'AL': 67.2, 'AM': 58.0, 'AO': 57.9, 'AR': 68.4, 'AT': 74.9, 'AU': 79.3, 'AW': 87.8, 'AZ': 64.0, 'BA': 59.6, 'BB': 88.0, 'BE': 68.6, 'BG': 69.9, 'BH': 59.8, 'BJ': 58.6, 'BM': 84.5, 'BN': 91.9, 'BO': 62.7, 'BT': 90.0, 'BW': 84.5, 'BY': 62.6, 'CA': 79.8, 'CG': 57.0, 'CH': 85.2, 'CI': 53.1, 'CL': 68.6, 'CN': 66.0, 'CV': 80.7, 'CY': 73.3, 'CZ': 83.5, 'DE': 69.3, 'DJ': 57.1, 'DK': 79.5, 'DO': 76.2, 'DZ': 54.0, 'EE': 81.2, 'EG': 50.0, 'ER': 55.1, 'ES': 68.7, 'FI': 82.3, 'FJ': 82.8, 'FM': 92.2, 'FR': 64.0, 'GA': 67.7, 'GB': 70.7, 'GE': 56.9, 'GH': 67.1, 'GL': 79.5, 'GM': 66.2, 'GN': 52.8, 'GQ': 62.9, 'GR': 70.5, 'GU': 86.5, 'GW': 56.3, 'HK': 79.2, 'HR': 77.6, 'HU': 74.5, 'ID': 52.7, 'IE': 78.7, 'IS': 88.8, 'IT': 73.6, 'JO': 60.1, 'JP': 87.7, 'KG': 65.3, 'KH': 71.5, 'KI': 87.5, 'KM': 61.6, 'KW': 73.0, 'KY': 91.7, 'KZ': 62.0, 'LA': 75.3, 'LI': 92.3, 'LK': 64.9, 'LR': 63.2, 'LS': 65.4, 'LT': 82.0, 'LU': 86.5, 'LV': 79.8, 'MA': 56.1, 'MC': 87.6, 'MD': 63.6, 'ME': 73.5, 'MG': 56.4, 'MH': 92.2, 'MK': 72.2, 'MN': 75.5, 'MO': 84.3, 'MR': 54.1, 'MT': 83.8, 'MU': 81.9, 'MW': 62.7, 'MY': 71.6, 'NA': 78.6, 'NC': 70.7, 'NI': 65.4, 'NL': 75.0, 'NO': 84.5, 'NP': 57.8, 'NR': 86.9, 'NZ': 86.3, 'OM': 76.0, 'PA': 69.9, 'PE': 56.9, 'PF': 75.7, 'PG': 56.0, 'PH': 51.0, 'PL': 77.8, 'PT': 77.9, 'PW': 88.4, 'PY': 68.0, 'QA': 83.9, 'RO': 69.2, 'RS': 59.9, 'RW': 67.7, 'SA': 65.9, 'SB': 78.7, 'SC': 86.1, 'SE': 80.5, 'SG': 89.0, 'SI': 81.0, 'SK': 77.3, 'SL': 58.8, 'SM': 90.6, 'SN': 62.7, 'SR': 76.1, 'ST': 75.2, 'SV': 67.6, 'TG': 50.7, 'TH': 55.8, 'TJ': 60.4, 'TL': 76.9, 'TM': 69.7, 'TN': 53.4, 'TO': 88.6, 'TR': 50.2, 'TV': 90.5, 'TZ': 57.3, 'UA': 59.8, 'UG': 50.4, 'US': 60.3, 'UY': 88.4, 'UZ': 67.4, 'VI': 82.6, 'VN': 67.7, 'VU': 82.3, 'WS': 89.0, 'XK': 62.5, 'ZM': 64.6, 'ZW': 50.3}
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
cold=sum(v<10 for v in mm)
print(x['name'],x.get('admin1'),cc,'coldest',round(lo,1),'warmest',round(hi,1),'months under 10:',cold,'days of 35+:',round(hot,1),'PASS' if lo>=8.5 and cold<=2 and hi>=18.5 and hot<=45 else 'FAIL')
