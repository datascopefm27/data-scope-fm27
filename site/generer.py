"""Assemble la page du site : accueil.html + le constructeur + le modele de page, dans un seul fichier index.html.

A relancer apres chaque changement de construire.py ou de modele.html :  python site/generer.py
"""
import json, os
ici = os.path.dirname(os.path.abspath(__file__)); racine = os.path.dirname(ici)
lis = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
enc = lambda s: json.dumps(s, ensure_ascii=False).replace('</', '<\\/')
page = lis(ici, 'accueil.html').replace('__PY__', enc(lis(racine, 'construire.py'))).replace('__MODELE__', enc(lis(racine, 'modele.html')))
open(os.path.join(ici, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
print('site/index.html :', round(len(page.encode('utf-8')) / 1024), 'Ko')
