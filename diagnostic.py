"""Diagnostic d'une sauvegarde Football Manager : que pourra-t-on analyser ?

Ne modifie jamais la sauvegarde : elle est copiee, et seule la copie est lue.
Aucune donnee n'est envoyee ailleurs. Aucun nom de club n'est ecrit dans ce script :
tout est detecte dans la sauvegarde.

Usage :  python diagnostic.py [--save CHEMIN.fm] [--fmsave CHEMIN\\fmsave.exe] [--travail DOSSIER]
"""
import collections as C, csv, glob, json, os, re, shutil, statistics as st, subprocess, sys

csv.field_size_limit(10**9)
ICI = os.path.dirname(os.path.abspath(__file__))
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')


def arg(nom, defaut=None):
    return sys.argv[sys.argv.index(nom) + 1] if nom in sys.argv else defaut


# dossiers de Football Manager selon le systeme : Windows (avec ou sans OneDrive), puis Mac
RACINES = [os.path.expanduser(p) for p in (r'~\Documents\Sports Interactive', r'~\OneDrive\Documents\Sports Interactive',
           '~/Library/Application Support/Sports Interactive', '~/Documents/Sports Interactive')]


def trouver_fmsave():
    for c in (arg('--fmsave'), os.path.join(ICI, '.venv', 'Scripts', 'fmsave.exe'), os.path.join(ICI, '.venv', 'bin', 'fmsave'), shutil.which('fmsave')):
        if c and os.path.exists(c): return c
    sys.exit("fmsave introuvable. Lance d'abord installer.cmd, ou indique --fmsave CHEMIN.")


def trouver_save():
    s = arg('--save')
    if s: return s
    f = [x for r in RACINES for x in glob.glob(os.path.join(r, 'Football Manager 2*', 'games', '*.fm'))]
    if not f: sys.exit('Aucune sauvegarde trouvee dans :\n  ' + '\n  '.join(RACINES) + '\nIndique son emplacement : --save CHEMIN.fm')
    return max(f, key=os.path.getmtime)          # la plus recente


FM = trouver_fmsave(); SRC = trouver_save(); print('Sauvegarde lue :', SRC)
TRAVAIL = arg('--travail', os.path.join(ICI, 'travail')); os.makedirs(TRAVAIL, exist_ok=True)
COPIE = os.path.join(TRAVAIL, 'copie.fm')
if not os.path.exists(COPIE) or os.path.getmtime(SRC) > os.path.getmtime(COPIE) or os.path.getsize(SRC) != os.path.getsize(COPIE):
    print('Copie de la sauvegarde...'); shutil.copy2(SRC, COPIE)


def lire(table, *scope, colonnes=None, fmt='json'):
    sortie = os.path.join(TRAVAIL, table + scope[0].replace('--', '-') + '.' + fmt)
    cmd = [FM, 'export', COPIE, table, *scope, '--format', fmt, '-o', sortie] + (['--columns', colonnes] if colonnes else [])
    if not (os.path.exists(sortie) and os.path.getmtime(sortie) >= os.path.getmtime(COPIE)):      # deja lu pour cette sauvegarde : on ne relit pas
        print('  lecture :', table, ' '.join(scope))
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode: sys.exit('Lecture impossible : ' + table + '\n' + r.stderr[-500:])
    if fmt == 'json': return json.load(open(sortie, encoding='utf-8-sig'))
    return list(csv.DictReader(open(sortie, encoding='utf-8-sig')))


f = lambda v: float(v or 0)
info = subprocess.run([FM, 'info', COPIE], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
lu = lambda cle: (re.search(cle + r'\s+(.+)', info) or [None, '?'])[1].strip()
JOUR = lu('In-game date')

# ---- le club dirige, detecte dans la sauvegarde
moi = lire('clubs', '--managed-club')[0]
EQUIPE = next(t['team_id'] for t in (moi['teams'] if isinstance(moi['teams'], list) else json.loads(moi['teams'])) if t['slot'] == 0)
clubs = {c['uid']: c for c in lire('clubs', '--all', colonnes='uid,short_name,reputation,nation_id,gender', fmt='csv')}
GENRE = clubs[str(moi['uid'])]['gender']

# ---- championnats presents dans la sauvegarde (ceux qui ont un classement)
ligues = {}
for t in lire('league-tables', '--all'):
    rows = t['rows'] if isinstance(t['rows'], list) else json.loads(t['rows'])
    u = [str(r['club_uid']) for r in rows if r.get('club_uid') and r.get('team_slot') == 0 and r.get('played')]
    if len(u) >= 8 and len(u) > len(ligues.get(t['competition_id'], [])): ligues[t['competition_id']] = u
club_ligue = {}
for cid, u in sorted(ligues.items(), key=lambda x: len(x[1])):
    for x in u: club_ligue[x] = cid
# un championnat national : presque tous ses clubs sont du meme pays (cela ecarte les coupes d'Europe, qui ont aussi un classement)
def national(cid):
    n = C.Counter(clubs[u]['nation_id'] for u in ligues[cid] if u in clubs); return bool(n) and n.most_common(1)[0][1] >= .9 * len(ligues[cid])
ligues = {c: u for c, u in ligues.items() if national(c)}
club_ligue = {}
for cid, u in sorted(ligues.items(), key=lambda x: len(x[1])):
    for x in u: club_ligue[x] = cid
MA_LIGUE = club_ligue.get(str(moi['uid']))
# une coupe officielle a des tours nommes (quart, demi, finale) ; les matchs amicaux n'en ont pas
COUPES = {x['competition_id'] for x in lire('stages', '--all') if x.get('round') in ('quarter_final', 'semi_final', 'final')}
TABLES = {t['competition_id'] for t in lire('league-tables', '--all')}
officielle = lambda cid: cid == MA_LIGUE or cid in COUPES
force = lambda cid: st.mean(f(clubs[u]['reputation']) for u in ligues[cid] if u in clubs)
nom = lambda cid: ', '.join(clubs[u]['short_name'] for u in sorted(ligues[cid], key=lambda u: -f(clubs[u]['reputation']))[:3] if u in clubs)

# ---- niveau de detail des stats, championnat par championnat
D = C.defaultdict(lambda: [0, 0])
for r in lire('player-season-stats', '--all', colonnes='player_uid,kind,club_uid,team_slot,minutes,high_intensity_sprints,possession_won', fmt='csv'):
    if r['kind'] == 'league' and r['team_slot'] == '0' and f(r['minutes']) >= 270 and r['club_uid'] in club_ligue:
        d = D[club_ligue[r['club_uid']]]; d[0] += 1; d[1] += f(r['high_intensity_sprints']) > 0 or f(r['possession_won']) > 0
complet = [c for c, (n, k) in D.items() if n >= 40 and k / n >= .9 and clubs[ligues[c][0]]['gender'] == GENRE]
partiel = [c for c, (n, k) in D.items() if n >= 40 and .1 <= k / n < .9]
# le vivier du scouting : tous les championnats jouables de la sauvegarde, c'est-a-dire ceux dont les stats sont completes
vivier = sorted(complet, key=lambda c: -force(c))
reference = vivier

# ---- les matchs du club : saison en cours trouvee par les dates, quel que soit le pays
fx = [r for r in lire('fixtures', '--managed-club') if EQUIPE in (r['home_team_id'], r['away_team_id'])]
tm = lire('team-match-stats', '--managed-club'); pm = lire('player-match-stats', '--managed-club')
joues = sorted((r for r in fx if r['played'] and r['date'] <= JOUR and officielle(r['competition_id'])), key=lambda r: r['date'])
import datetime as dt
jour = lambda s: dt.date.fromisoformat(s)
chp = [r['date'] for r in joues if r['competition_id'] == MA_LIGUE] or [r['date'] for r in joues]
debut = chp[-1] if chp else JOUR
for a, b in zip(reversed(chp[:-1]), reversed(chp[1:])):      # on remonte les matchs de championnat tant qu'il n'y a pas de treve de plus de 45 jours :
    if (jour(b) - jour(a)).days > 45: break                   # cela marche pour une saison aout-mai comme pour une saison sur l'annee civile
    debut = a
debut = str(jour(debut) - dt.timedelta(days=30))              # les coupes peuvent commencer un peu avant le championnat
saison = [r for r in joues if r['date'] >= debut]
stats_eq = {(r['date'], r['home_team_id']) for r in tm if r['team_id'] == EQUIPE and r.get('expected_goals') is not None}
nb_j = C.Counter((r['date'], r['opponent_team_id']) for r in pm if r['minutes'])
compets = C.defaultdict(lambda: [0, 0, 0])
for r in saison:
    adv = r['away_team_id'] if r['home_team_id'] == EQUIPE else r['home_team_id']; c = compets[r['competition_id']]
    c[0] += 1; c[1] += (r['date'], r['home_team_id']) in stats_eq; c[2] += nb_j[r['date'], adv] >= 11
amical = lambda cid, n: False

# ---- pack de logos installe pour le jeu (facultatif)
packs = [p for r in RACINES for p in glob.glob(os.path.join(r, 'Football Manager 2*', 'graphics', '*')) if os.path.isdir(p)]

# ---- rapport
L = []; w = L.append
w('DIAGNOSTIC DE LA SAUVEGARDE'); w('=' * 27)
w(f"Jeu : {lu('Game')}, version {lu('Build')}"); w(f'Date dans le jeu : {JOUR}'); w(f"Club dirige : {moi['name']}")
w(f"Saison en cours : depuis le {debut}, {len(saison)} matchs joues")
w(''); w('1. TON CHAMPIONNAT  (affiche dans le tableau de bord)')
if MA_LIGUE is None: w('   Non trouve : ton club n\'apparait dans aucun classement de la sauvegarde.')
else:
    n, k = D.get(MA_LIGUE, [0, 0]); w(f'   {len(ligues[MA_LIGUE])} clubs, dont {nom(MA_LIGUE)}')
    w(f"   Stats detaillees des joueurs : {round(100 * k / n) if n else 0} % ({'complet' if MA_LIGUE in complet else 'incomplet'})")
w(''); w('2. TES COMPETITIONS CETTE SAISON  (affichees dans le tableau de bord)')
for cid, c in sorted(compets.items(), key=lambda x: -x[1][0]):
    w(f"   {'Championnat' if cid == MA_LIGUE else 'Coupe ' + str(cid):<26} {c[0]:>2} matchs | stats d'equipe : {c[1]:>2} | detail joueur par joueur : {c[2]:>2}" + ('   (amicaux ou non detailles)' if amical(cid, c) else ''))
w(''); w('3. CHAMPIONNATS DE LA SAUVEGARDE')
w(f'   {len(ligues)} championnats nationaux avec classement, dont {len(complet)} avec des stats detaillees completes et {len(partiel)} partielles.')
w('   Les joueurs des autres divisions n\'ont que des stats de base : ils ne peuvent pas etre compares finement.')
w(''); w('4. SCOUTING')
w(f'   Vivier : les {len(vivier)} championnats jouables de ta sauvegarde, soit {sum(D[c][0] for c in vivier)} joueurs avec 270 minutes ou plus.')
w('   Un joueur est compare aux joueurs du meme poste de tout ce vivier, avec une correction selon la force de son championnat.')
w('   Les plus forts du vivier :')
for c in vivier[:8]: w(f"   - {nom(c)}  ({D[c][0]} joueurs){'  <- ton championnat' if c == MA_LIGUE else ''}")
if len(vivier) > 8: w(f'   ... et {len(vivier) - 8} autres.')
if MA_LIGUE in vivier and MA_LIGUE not in vivier[:8]: w(f'   Ton championnat est le {vivier.index(MA_LIGUE) + 1}e du vivier par la force.')
if partiel: w(f'   {len(partiel)} championnat(s) aux stats partielles sont laisses de cote.')
w('   La force d\'un championnat est la reputation moyenne de ses clubs dans le jeu.')
w(''); w('5. LOGOS'); w('   Pack trouve : ' + ', '.join(os.path.basename(p) for p in packs) if packs else '   Aucun pack de logos installe : la page affichera des initiales.')
w(''); w('6. CE QUI SERA DISPONIBLE')
tot = sum(c[0] for cid, c in compets.items() if not amical(cid, c)); eq = sum(c[1] for c in compets.values()); jo = sum(c[2] for cid, c in compets.items() if not amical(cid, c))
ok = lambda b: 'OUI' if b else 'NON'
w(f'   Rapport mensuel et analyse de match : {ok(eq > 0)}  ({eq} matchs avec stats d\'equipe)')
w(f'   Notes et associations de joueurs    : {ok(jo > 0)}  ({jo} matchs sur {tot} avec le detail des joueurs ; le jeu efface les plus anciens)')
w(f'   Centiles, recrutement, tops         : {ok(len(vivier) > 0 and MA_LIGUE in complet)}')
w(f'   Classement et fiche adversaire      : {ok(MA_LIGUE is not None)}')
# ---- les autres sauvegardes du meme dossier : les plus anciennes de la saison gardent le detail des premiers matchs
w(''); w('7. SAUVEGARDES PLUS ANCIENNES')
autres = sorted((x for x in glob.glob(os.path.join(os.path.dirname(os.path.abspath(SRC)), '*.fm')) if os.path.abspath(x) != os.path.abspath(SRC)), key=os.path.getmtime, reverse=True)[:15]
utiles = []
for x in autres:                      # lecture de la date seulement, sans rien ecrire
    try: d = (re.search(r'In-game date\s+(\d{4}-\d\d-\d\d)', subprocess.run([FM, 'info', x], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=180).stdout) or [None, None])[1]
    except Exception: d = None
    if d and debut <= d < JOUR: utiles.append((d, os.path.basename(x)))
if jo >= tot: w('   Rien a recuperer : tous tes matchs de la saison ont deja le detail des joueurs.')
elif utiles:
    w(f'   Il manque le detail des joueurs pour {tot - jo} match(s). Ces sauvegardes datent de la meme saison et peuvent le contenir :')
    for d, n in sorted(utiles): w(f'   - {n}  (date dans le jeu : {d})')
    w('   Ne les supprime pas. Verifie qu\'elles viennent bien de la meme carriere.')
else: w(f'   Il manque le detail des joueurs pour {tot - jo} match(s), et aucune sauvegarde plus ancienne de cette saison n\'a ete trouvee dans le dossier.')
w('   Conseil : garde tes sauvegardes automatiques, et relance l\'outil toutes les 10 a 15 rencontres.')
texte = '\n'.join(L); print('\n' + texte)
open(os.path.join(ICI, 'diagnostic.txt'), 'w', encoding='utf-8').write(texte + '\n')
# la meme chose en page web, plus agreable a lire : s'ouvre dans n'importe quel navigateur
import html
blocs = texte.split('\n\n'); corps = ''
for b in blocs[1:]:
    t, *reste = b.split('\n'); corps += '<section><h2>%s</h2><pre>%s</pre></section>' % (html.escape(t), html.escape('\n'.join(x[3:] if x.startswith('   ') else x for x in reste)))
entete = [x for x in blocs[0].split('\n')[2:]]
page = ('<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Diagnostic de la sauvegarde</title>'
        '<style>body{margin:0;background:#0d111a;color:#f1f5f9;font:15px/1.5 system-ui,Segoe UI,sans-serif}main{max-width:1000px;margin:auto;padding:24px 16px 48px}'
        'h1{font-size:26px;margin:0 0 4px}h1 b{color:#00d05f}.t{color:#9aa4b6;margin:0 0 18px}.k{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-bottom:18px}'
        '.k div{background:#171b22;border:1px solid #2f3641;border-radius:10px;padding:10px 14px}.k span{display:block;color:#9aa4b6;font-size:13px}.k b{font-size:16px}'
        'section{background:#171b22;border:1px solid #2f3641;border-radius:10px;padding:14px 16px;margin-bottom:12px}h2{font-size:15px;margin:0 0 8px;padding-left:10px;border-left:3px solid #00d05f}'
        'pre{margin:0;font:13.5px/1.55 ui-monospace,Consolas,monospace;white-space:pre-wrap;color:#dbe2ec}</style><main><h1><b>Diagnostic</b> de la sauvegarde</h1>'
        '<p class="t">Ce que cette partie permet d\'analyser. Aucune donnee n\'a quitte cet ordinateur.</p><div class="k">'
        + ''.join('<div><span>%s</span><b>%s</b></div>' % tuple(html.escape(y.strip()) for y in x.split(' : ', 1)) for x in entete if ' : ' in x) + '</div>' + corps + '</main></html>')
open(os.path.join(ICI, 'diagnostic.html'), 'w', encoding='utf-8').write(page)
print('\nPage a ouvrir dans le navigateur :', os.path.join(ICI, 'diagnostic.html'))
json.dump({'jour': JOUR, 'club_uid': moi['uid'], 'equipe': EQUIPE, 'ligue': MA_LIGUE, 'debut_saison': debut, 'vivier': vivier, 'complets': complet,
           'competitions': {str(k): v for k, v in compets.items()}}, open(os.path.join(TRAVAIL, 'perimetre.json'), 'w', encoding='utf-8'), indent=1)
