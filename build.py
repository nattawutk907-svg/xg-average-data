"""Puts teams.txt into data.json. Usage: python3 build.py D/M/YYYY (date the team rows were read)
Refuses domestic leagues that are incomplete or whose total xG and xGA disagree: every xG is someone's xGA."""
import json, sys
SIZE = dict(epl=20, bundesliga=18, seriea=20, laliga=20, ucl=36)
rows = {k: [] for k in SIZE}
for line in open('teams.txt', encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    k, n, mp, f, a = line.rstrip('\n').split('|')
    mp = int(mp); total = lambda v: round(float(v) * mp, 3) if v else None
    assert all(not v or .3 < float(v) < 5 for v in (f, a)), line
    rows[k].append(dict(n=n, mp=mp, xgf=total(f), xga=total(a)))
d = json.load(open('data.json', encoding='utf-8'))
for k, ts in rows.items():
    assert len({t['n'] for t in ts}) == len(ts) == SIZE[k], (k, len(ts))
    F, A = (sum(t[c] or 0 for t in ts) for c in ('xgf', 'xga')); m = sum(t['mp'] for t in ts)
    print(k, len(ts), 'xG %.3f xGA %.3f league %.3f' % (F / m, A / m, d['leagues'][k]['x'] / 2))
    if k != 'ucl': assert abs(F - A) / A < .02, k
    d['leagues'][k].update(teams=ts, tat=sys.argv[1])
json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
