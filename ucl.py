"""Champions League league phase only (no qualifiers), from FotMob's public table page. Usage: python3 ucl.py
Writes leagues.ucl in data.json. Leaves the file alone if the page is incomplete or does not add up."""
import json, re, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
NAMES = {'Slavia Prague': 'Slavia Praha', 'PSV Eindhoven': 'PSV', 'FC Porto': 'Porto', 'Sabah FK': 'Sabah'}
req = urllib.request.Request('https://www.fotmob.com/leagues/42/table/champions-league', headers={'User-Agent': 'Mozilla/5.0 (compatible; xg-average-data)'})
page = urllib.request.urlopen(req, timeout=30).read().decode()
p = json.loads(re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)[1])['props']['pageProps']
assert p['details']['selectedSeason'] == '2026/2027', p['details'].get('selectedSeason')
rows = p['table'][0]['data']['table']['xg']
d = json.load(open('data.json', encoding='utf-8')); lg = d['leagues']['ucl']
ts = [dict(n=NAMES.get(r['name'], r['name']), mp=r['played'], xgf=round(r['xg'], 3), xga=round(r['xgConceded'], 3)) for r in rows]
assert len(ts) == 36 and {t['n'] for t in ts} == {t['n'] for t in lg['teams']}, {t['n'] for t in ts} ^ {t['n'] for t in lg['teams']}
assert all(0 < t['mp'] <= 8 for t in ts)
F, A = sum(t['xgf'] for t in ts), sum(t['xga'] for t in ts); m = sum(t['mp'] for t in ts) / 2
goals = sum(int(r['scoresStr'].split('-')[0]) for r in rows)
print('matches', m, 'xG %.2f xGA %.2f goals %d' % (F, A, goals))
assert m == int(m) and abs(F - A) / A < .01
now = datetime.now(ZoneInfo('Asia/Bangkok')); at = f'{now.day}/{now.month}/{now.year}'
lg.update(x=round(F / m, 3), g=round(goals / m, 2), m=int(m), of=144, at=at, src='FotMob', note='เฉพาะลีกเฟส ไม่รวมรอบคัดเลือก', teams=sorted(ts, key=lambda t: -t['xgf']), tat=at)
json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print({k: v for k, v in lg.items() if k not in ('teams', 'fx')})
for t in lg['teams']: print(t['n'], t['mp'], '%.2f %.2f' % (t['xgf'] / t['mp'], t['xga'] / t['mp']))
