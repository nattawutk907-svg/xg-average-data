"""Adds UEFA club rank `r` and 2026/27 European cup `c` (UCL, UEL, UCO) to every team row in data.json.
Rank: "Europe Ranking" on the club pages of football-coefficient.eu (five-season total). Cup: FotMob league-phase tables.
Usage: python3 uefa.py. Weekly is enough. Nothing is written unless every page is read and checks out. fotmob.py keeps r and c."""
import json, re, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
S = 'https://www.football-coefficient.eu'
COUNTRY = dict(epl='3-england', bundesliga='2-germany', seriea='4-italy', laliga='1-spain')
CUPS = dict(UCL='42/table/champions-league', UEL='73/table/europa-league', UCO='10216/table/conference-league')
SLUG = """arsenal-fc=Arsenal|manchester-city=Manchester City|brighton-hove-albion=Brighton & Hove Albion|liverpool=Liverpool|leeds-united=Leeds United|brentford-fc=Brentford|aston-villa=Aston Villa|newcastle-united=Newcastle United|hull-city-afc=Hull City|chelsea-fc=Chelsea|afc-bournemouth=AFC Bournemouth|tottenham-hotspur=Tottenham Hotspur|nottingham-forest=Nottingham Forest|everton=Everton|coventry=Coventry City|sunderland=Sunderland|fulham-fc=Fulham|crystal-palace-fc=Crystal Palace|ipswich=Ipswich Town|manchester-united=Manchester United
leverkusen=Bayer Leverkusen|sc-freiburg=Freiburg|borussia-dortmund=Borussia Dortmund|bayern-muenchen=Bayern München|rb-leipzig=RB Leipzig|augsburg=Augsburg|sv-elversberg=Elversberg|eintracht-frankfurt=Eintracht Frankfurt|hoffenheim=Hoffenheim|werder-bremen=Werder Bremen|1-fc-koeln=Köln|mainz=Mainz 05|vfb-stuttgart=VfB Stuttgart|hamburger-sv=Hamburger SV|sc-paderborn-07=Paderborn|fc-schalke-04=Schalke 04|1-fc-union-berlin=Union Berlin|moenchengladbach=Mönchengladbach
ss-lazio=Lazio|internazionale-milano=Inter|ac-milan=AC Milan|as-roma=Roma|como=Como|juventus=Juventus|frosinone-calcio=Frosinone|bologna-fc=Bologna|atalanta-bc=Atalanta|ssc-napoli=Napoli|torino-fc=Torino|monza=Monza|cagliari-calcio=Cagliari|genoa-cfc=Genoa|sassuolo=Sassuolo|us-lecce=Lecce|fiorentina=Fiorentina|udinese-calcio=Udinese|venezia-fc=Venezia|parma-calcio-1913=Parma
barcelona=Barcelona|real-madrid=Real Madrid|atletico-madrid=Atlético Madrid|real-betis=Real Betis|sevilla=Sevilla|athletic-bilbao=Athletic Club|villarreal=Villarreal|real-sociedad=Real Sociedad|cd-alaves=Alavés|espanyol-barcelona=Espanyol|rayo-vallecano=Rayo Vallecano|racing-santander=Racing Santander|deportivo-la-coruna=Deportivo La Coruña|ca-osasuna=Osasuna|valencia=Valencia|getafe=Getafe|celta-de-vigo=Celta de Vigo|levante-u-d=Levante|elche-cf=Elche|malaga=Málaga"""
SLUG = dict(x.split('=') for x in SLUG.replace('\n', '|').split('|'))
FM = {'Milan': 'AC Milan', 'Deportivo Alavés': 'Alavés', 'Deportivo A Coruña': 'Deportivo La Coruña', 'Celta Vigo': 'Celta de Vigo', '1. FC Köln': 'Köln', 'Borussia Mönchengladbach': 'Mönchengladbach'}
def get(u):
    for i in range(3):  # retry dropped connections only, never a refusal
        time.sleep(.3 + 3 * i)
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; xg-average-data)'}), timeout=30).read().decode()
        except urllib.error.HTTPError: raise
        except OSError:
            if i == 2: raise
d = json.load(open('data.json', encoding='utf-8')); rows = {k: {t['n']: t for t in d['leagues'][k]['teams']} for k in COUNTRY}
paths, cup = {}, {}
for k, c in COUNTRY.items():
    s = get(f'{S}/country/{c}/')
    t = max((t for t in re.findall(r'<table.*?</table>', s, re.S) if 'Pts' in t), key=len)
    for p in set(re.findall(r'href="(/team/[^"?#]+)', t)): paths[p] = (k, SLUG[p.split('/')[2].split('-', 1)[1]])
every = {(k, n) for k in rows for n in rows[k]}
assert set(paths.values()) == every, set(paths.values()) ^ every
def rank(p):
    m = re.search(r'Europe Ranking</div>\s*<div class="cd-kpi__value">\s*([^<]*?)\s*</div>', get(S + p))
    return p, m and m[1]
with ThreadPoolExecutor(3) as e: got = dict(e.map(rank, paths))
bad = {p: v for p, v in got.items() if not re.fullmatch(r'#\d+', v or '')}
if bad: print('no rank:', bad)
for c, u in CUPS.items():
    p = json.loads(re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>', get('https://www.fotmob.com/leagues/' + u), re.S)[1])['props']['pageProps']
    assert p['details']['selectedSeason'] == '2026/2027'
    a = p['table'][0]['data']['table']['all']; assert len(a) == 36, (c, len(a))
    for x in a:
        n = FM.get(x['name'], x['name'])
        for k in rows:
            if n in rows[k]: assert n not in cup, n; cup[n] = c
for p, (k, n) in paths.items():
    t = rows[k][n]; t.pop('r', None); t.pop('c', None)
    if p not in bad: t['r'] = int(got[p][1:])
    if n in cup: t['c'] = cup[n]
for k in rows: print(k, 'cups', sum(n in cup for n in rows[k]), '|', ', '.join(f"{n} {t.get('r', '-')}{' ' + t['c'] if 'c' in t else ''}" for n, t in sorted(rows[k].items(), key=lambda x: x[1].get('r', 9999))))
json.dump(d, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
