"""League averages and team rows for the four leagues, from FotMob's public table pages.
Usage: python3 fotmob.py [id ...]. Writes leagues.<id> in data.json; a league whose page is incomplete or does not add up is left alone."""
import json, re, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
NAMES = {'Borussia Mönchengladbach': 'Mönchengladbach', '1. FC Köln': 'Köln',
         'Milan': 'AC Milan', 'Deportivo Alavés': 'Alavés', 'Deportivo A Coruña': 'Deportivo La Coruña', 'Celta Vigo': 'Celta de Vigo'}
#         page, teams, matches per team, note
LEAGUES = dict(
    epl=('47/table/premier-league', 20, 38, ''), bundesliga=('54/table/bundesliga', 18, 34, ''),
    seriea=('55/table/serie', 20, 38, ''), laliga=('87/table/laliga', 20, 38, ''))
now = datetime.now(ZoneInfo('Asia/Bangkok')); at = f'{now.day}/{now.month}/{now.year}'
d = json.load(open('data.json', encoding='utf-8')); failed = 0
for k in sys.argv[1:] or LEAGUES:
    path, size, games, note = LEAGUES[k]
    try:
        req = urllib.request.Request('https://www.fotmob.com/leagues/' + path, headers={'User-Agent': 'Mozilla/5.0 (compatible; xg-average-data)'})
        page = urllib.request.urlopen(req, timeout=30).read().decode()
        p = json.loads(re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)[1])['props']['pageProps']
        assert p['details']['selectedSeason'] == '2026/2027', p['details']['selectedSeason']
        rows = p['table'][0]['data']['table']['xg']; lg = d['leagues'].get(k, {})
        ts = [dict(n=NAMES.get(r['name'], r['name']), mp=r['played'], xgf=round(r['xg'], 3), xga=round(r['xgConceded'], 3)) for r in rows]
        names = {t['n'] for t in ts}; old = {t['n'] for t in lg.get('teams', [])} or names
        assert len(ts) == size and names == old, names ^ old
        assert all(0 < t['mp'] <= games for t in ts)
        euro = {t['n']: {a: t[a] for a in 'rc' if a in t} for t in lg.get('teams', [])}  # written by uefa.py
        F, A = sum(t['xgf'] for t in ts), sum(t['xga'] for t in ts); m = sum(t['mp'] for t in ts) / 2
        goals = sum(int(r['scoresStr'].split('-')[0]) for r in rows)
        assert m == int(m) and m >= lg.get('m', 0) and abs(F - A) / A < .01, (m, F, A)
        lg.update(x=round(F / m, 3), g=round(goals / m, 2), m=int(m), of=size * games // 2, at=at, src='FotMob', teams=sorted(ts, key=lambda t: -t['xgf'] / t['mp']), tat=at)
        for t in lg['teams']: t.update(euro.get(t['n'], {}))
        if note: lg['note'] = note
        d['leagues'][k] = lg
        print(k, {a: b for a, b in lg.items() if a not in ('teams', 'fx')}, 'xG %.2f xGA %.2f' % (F, A))
    except Exception as e:
        failed = 1; print(k, 'KEPT OLD VALUES:', type(e).__name__, e)
json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
sys.exit(failed)
