"""Puts upcoming matches into data.json as leagues.<id>.fx = [round, UTC time or bare date, home, away].
Sources: openfootball/football.json (public domain) plus times.txt. Usage: python3 fixtures.py"""
import json, urllib.request
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
SRC = dict(epl='en.1', championship='en.2', bundesliga='de.1', seriea='it.1', laliga='es.1')
NAMES = {  # openfootball name -> teams.txt name, where dropping FC/AFC is not enough
 'AFC Bournemouth': 'AFC Bournemouth', '1. FC Köln': 'Köln', '1. FC Union Berlin': 'Union Berlin', '1. FSV Mainz 05': 'Mainz 05',
 'Bayer 04 Leverkusen': 'Bayer Leverkusen', 'Borussia Mönchengladbach': 'Mönchengladbach', 'SC Freiburg': 'Freiburg', 'SC Paderborn 07': 'Paderborn',
 'SV 07 Elversberg': 'Elversberg', 'SV Werder Bremen': 'Werder Bremen', 'TSG 1899 Hoffenheim': 'Hoffenheim',
 'AC Monza': 'Monza', 'ACF Fiorentina': 'Fiorentina', 'AS Roma': 'Roma', 'Atalanta BC': 'Atalanta', 'Bologna FC 1909': 'Bologna', 'Cagliari Calcio': 'Cagliari',
 'Como 1907': 'Como', 'FC Internazionale Milano': 'Inter', 'Frosinone Calcio': 'Frosinone', 'Genoa CFC': 'Genoa', 'Parma Calcio 1913': 'Parma', 'SS Lazio': 'Lazio',
 'SSC Napoli': 'Napoli', 'US Lecce': 'Lecce', 'US Sassuolo Calcio': 'Sassuolo', 'Udinese Calcio': 'Udinese',
 'CA Osasuna': 'Osasuna', 'Club Atlético de Madrid': 'Atlético Madrid', 'Deportivo Alavés': 'Alavés', 'Elche CF': 'Elche', 'Getafe CF': 'Getafe', 'Levante UD': 'Levante',
 'Málaga CF': 'Málaga', 'RC Celta de Vigo': 'Celta de Vigo', 'RC Deportivo La Coruña': 'Deportivo La Coruña', 'RCD Espanyol de Barcelona': 'Espanyol',
 'Rayo Vallecano de Madrid': 'Rayo Vallecano', 'Real Betis Balompié': 'Real Betis', 'Real Madrid CF': 'Real Madrid', 'Real Racing Club de Santander': 'Racing Santander',
 'Real Sociedad de Fútbol': 'Real Sociedad', 'Valencia CF': 'Valencia', 'Villarreal CF': 'Villarreal'}
clean = lambda n: NAMES.get(n) or n.removeprefix('FC ').removesuffix(' AFC').removesuffix(' FC')
def utc(k, day, time):
    if not time: return day
    z = ZoneInfo('Europe/London' if k in ('epl', 'championship') else 'Europe/Berlin')
    return datetime.fromisoformat(f'{day}T{time}').replace(tzinfo=z).astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
fixed = {}
for line in open('times.txt', encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    k, rd, when, h, a = line.strip().split('|')
    fixed[k, h, a] = [int(rd), utc(k, *(when.split(' ') + [None])[:2]), h, a]
d = json.load(open('data.json', encoding='utf-8')); since = (date.today() - timedelta(3)).isoformat()
for k, lg in d['leagues'].items():
    known = {t['n'] for t in lg['teams']}; games = {}
    if k in SRC:
        with urllib.request.urlopen(f'https://raw.githubusercontent.com/openfootball/football.json/master/2026-27/{SRC[k]}.json', timeout=30) as r:
            for m in json.load(r)['matches']:
                if m.get('score'): continue
                h, a = clean(m['team1']), clean(m['team2'])
                games[h, a] = [int(m['round'].split()[-1]), utc(k, m['date'], m.get('time')), h, a]
    for (kk, h, a), g in fixed.items():
        if kk == k:
            assert k == 'ucl' or (h, a) in games, g
            games[h, a] = g
    missing = {n for g in games.values() for n in g[2:]} - known
    assert not missing, (k, missing)
    lg['fx'] = sorted((g for g in games.values() if g[1] >= since), key=lambda g: (g[1], g[2]))
    need = lg['x'] * 1.08; per = {t['n']: (t['xgf'] + t['xga']) / 2 / t['mp'] if t['xgf'] and t['xga'] else None for t in lg['teams']}  # same rule as the app
    first = lg['fx'][0][0] if lg['fx'] else None
    print(k, len(lg['fx']), 'round', first, [f"{h}-{a} {per[h] + per[a]:.2f}" for r, _, h, a in lg['fx'] if r == first and per[h] and per[a] and per[h] + per[a] >= need], 'of', sum(g[0] == first for g in lg['fx']), 'need %.2f' % need)
    if k == 'ucl' and lg['fx']:
        for r in {g[0] for g in lg['fx']}: assert len({n for g in lg['fx'] if g[0] == r for n in g[2:]}) == 36, r
d['updated'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ')  # the time the app shows as last update
json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
