# Data Scope FM27 : tableau de données pour Football Manager

Un outil gratuit qui lit **ta** sauvegarde Football Manager, sur **ton** ordinateur, pour en tirer des analyses.
Il ne modifie jamais une sauvegarde : celle qui est analysée est d'abord copiée, et c'est la copie qui est lue. Rien n'est envoyé ailleurs.
Ce dépôt ne contient aucune donnée de jeu, aucun logo et aucun nom de club.

> **État : première version.** Le tableau de bord se construit pour n'importe quel club : rapport mensuel et analyse
> de chaque match, collectif phase par phase, effectif, fiches des joueurs, comparaison et associations, forme et moral, fiche adversaire,
> tops du championnat, recrutement et verdict. Testé sur deux sauvegardes seulement, sous Windows. Des défauts sont probables.

**À quoi ça ressemble :** le fichier [`exemple/tableau-exemple.html`](exemple/tableau-exemple.html) est un tableau construit pour un club de deuxième division anglaise.
Télécharge-le et ouvre-le dans ton navigateur. Il est sans logos : les tiens viendront de ton propre pack, si tu en as un.

Projet de fans, sans lien avec Sports Interactive ni SEGA. Football Manager est une marque de Sports Interactive.

## En version site : déposer sa sauvegarde dans une page

Le dossier `site/` contient une page (`index.html`) où l'on glisse son fichier `.fm`. La
sauvegarde est lue dans le navigateur, sans rien installer et sans jamais être envoyée : la page
charge Pyodide (un Python pour navigateur) et fmsave, puis construit le même tableau de bord.

- Compte quelques minutes par lecture, sur un ordinateur, avec Chrome ou Edge.
- Les logos ne s'affichent pas : la page ne peut pas lire le pack installé sur l'ordinateur.
- Les matchs anciens ne sont pas repris d'autres sauvegardes : une seule est lue à la fois.
- La page en ligne compte ses visites avec GoatCounter, sans cookie et sans charger de script tiers :
  passages, provenance, lecture réussie ou échouée. Rien de la sauvegarde n'est transmis.
- Après un changement de `construire.py` ou de `modele.html`, relance `python site/generer.py`.

## Le plus simple : demander à Claude

Si tu as Claude sur ton ordinateur (application de bureau, onglet Code, ou Claude Code), colle-lui ce message :

```text
Installe l'outil https://github.com/datascopefm27/data-scope-fm27 puis construis le tableau de bord de ma sauvegarde
Football Manager la plus récente, et ouvre tableau.html dans mon navigateur.
```

## Sur Mac, sans Claude

1. Installe Python 3.12 ou plus récent depuis python.org (page « macOS »).
2. Sauvegarde ta partie dans Football Manager.
3. Ouvre l'application **Terminal**, colle cette ligne, puis appuie sur Entrée :

```bash
curl -fsSL https://raw.githubusercontent.com/datascopefm27/data-scope-fm27/main/demarrer.sh | bash
```

L'outil s'installe dans le dossier `data-scope-fm27` de ton dossier personnel. Compte 10 à 20 minutes la première fois.
Le tableau de bord s'ouvre dans ton navigateur : c'est le fichier `tableau.html`.

Si le Mac refuse de lire la sauvegarde, autorise le Terminal dans
Réglages Système > Confidentialité et sécurité > Fichiers et dossiers.

## Sur Windows, sans Claude

1. Installe Python 3.12 ou plus récent (python.org), en cochant « Add Python to PATH ».
2. Sur cette page, clique sur **Code**, puis **Download ZIP**, et décompresse l'archive.
3. Double-clique sur `installer.cmd`.
4. Sauvegarde ta partie dans Football Manager, puis double-clique sur `Construire.cmd`. Le tableau de bord s'ouvre dans ton navigateur.

`Diagnostic.cmd` donne seulement un résumé rapide de ce que la sauvegarde contient.

## Si la sauvegarde n'est pas trouvée

Donne son emplacement :
`bash Construire.command --save "/chemin/vers/ma partie.fm"` sur Mac,
`Construire.cmd --save "C:\chemin\vers\ma partie.fm"` sur Windows.

L'outil de lecture des sauvegardes est [fmsave](https://github.com/rhiever/fmsave), sous licence MIT.

## Ce que l'outil prend en compte

**Le jeu, pas le monde réel.** Dans la vraie vie, les données sont plus riches en Europe.
Dans Football Manager, non : le jeu calcule les mêmes stats pour tous les championnats
qu'il simule en détail, au Brésil comme en Espagne.

Ce qui change d'une partie à l'autre, c'est la liste des championnats **chargés** au
lancement de la carrière :

| Championnat dans ta sauvegarde | Ce que le jeu garde | Utilisable |
|---|---|---|
| Chargé et simulé en détail | Toutes les stats : xG, passes, duels, courses… | Oui, entièrement |
| Chargé en partie | Stats détaillées pour une partie des joueurs | En partie |
| Non chargé | Stats de base seulement : matchs, buts, note | Non, pas pour comparer |

Le diagnostic mesure cela pour ta sauvegarde et te le dit.

## Les règles, identiques pour tout le monde

- **Ton club** est celui que tu diriges. Il est détecté, jamais saisi.
- **Ton championnat** est le classement national où figure ton club.
- **Ta saison** est repérée par les dates des matchs de championnat. Une trêve de plus de
  45 jours marque le changement de saison. Cela marche pour une saison d'août à mai
  comme pour une saison sur l'année civile.
- **Matchs officiels** : le championnat, et les coupes qui ont des tours nommés
  (quart, demi, finale). Les matchs amicaux sont écartés.
- **Ce qui est affiché** : ton championnat et les compétitions que ton club joue cette saison.
- **Le scouting** : le vivier est fait de tous les championnats jouables de ta sauvegarde,
  c'est-à-dire ceux dont les stats sont complètes. Un joueur est comparé aux joueurs du
  même poste de tout ce vivier.
- **Deux saisons quand c'est possible** : les centiles portent sur la saison en cours et la
  précédente, si la sauvegarde garde le détail de celle-ci. Lors d'une première saison, ce
  n'est pas le cas : une seule saison est utilisée, et la page le dit.
- **Correction selon le niveau du championnat** : elle est mesurée dans ta sauvegarde, sur les
  joueurs qui ont changé de niveau entre les deux saisons. Les stats sont ramenées au niveau
  de ton championnat. La correction est bornée pour les championnats très éloignés du tien,
  faute de joueurs pour la mesurer. Sans deux saisons détaillées, il n'y a pas de correction.
- **Fiche joueur** : une fiche pour chaque joueur du vivier. Repères, radar du poste, toutes les
  stats par 90 minutes avec le rang dans son championnat, contrat, postes, pieds et joueurs
  qui lui ressemblent. Tout est calculé à partir de ce qu'il a fait sur le terrain.
- **La note sur 99** : place de la moyenne de ses centiles parmi les joueurs du même poste du
  groupe choisi (tous les championnats jouables, ton championnat, ou ta coupe continentale si
  tu la joues). Aucune conversion entre championnats : une note obtenue dans un championnat
  plus faible classe des chiffres, elle ne dit pas un niveau.
- **Équipe et mercato** : ton onze le mieux noté selon ta formation, ton poste le moins bien
  noté, et les joueurs mieux notés dans ton budget.
- **Le prix** : la valeur du jeu comparée à la médiane des joueurs semblables (même
  championnat, même poste, note et âge proches). C'est une comparaison, pas une estimation.
- **Tes joueurs à leur vrai poste** : ils sont classés au poste où tu les as le plus fait jouer
  cette saison. Sur la fiche, « Évalué comme » permet de choisir un autre poste à la main.
- **Le onze sur le terrain** : placé selon ta tactique, avec le joueur le plus aligné à chaque place.
- **Nuage de points** : deux stats au choix, par poste et par groupe de comparaison.
- **Championnats** : les championnats jouables de ta sauvegarde et leur niveau (réputation
  moyenne des clubs). Les noms ne sont pas dans la sauvegarde : le pays vient de la base du
  jeu, le nom de division n'est écrit que là où il est sûr.
- **Coupe continentale** : si tu la joues, Collectif te classe aussi parmi ses équipes.
- **Pas d'attributs cachés** : les attributs ne sont affichés que pour tes propres joueurs.
  L'outil ne lit ni le niveau ni le potentiel cachés des autres.
- **Ta tactique** : formation, mentalité et rôles sont lus dans la sauvegarde. Dans le Choix du
  DS, une stat demandée par un rôle compte double. Cette correspondance est un choix de l'outil.
- **Seuil de minutes** : un joueur compte à partir de 270 minutes en championnat.

## Les limites, à connaître

- **Le détail joueur par joueur s'efface.** Le jeu ne garde ce détail que pour les
  17 derniers matchs environ. L'outil range tout dans un stock qu'il ne vide jamais, et va
  chercher seul les matchs manquants dans tes sauvegardes plus anciennes de la même saison
  (sauvegardes automatiques comprises), si elles sont dans le même dossier. Ne les supprime pas.
- **Les compétitions n'ont pas de nom dans la sauvegarde.** Elles sont désignées par
  leurs clubs les plus connus, ou par un numéro.
- **Le onze adverse d'un match n'est pas dans la sauvegarde**, ni le rôle exact des
  joueurs, ni la position des ballons touchés. L'outil ne les invente pas.
- **Les logos** viennent du pack que tu as installé pour le jeu, s'il y en a un.
  Sinon, la page affiche des initiales. Aucun logo n'est fourni ici.
- **Versions du jeu** : fmsave lit Football Manager 26 et 27. Une version très récente
  du jeu peut n'être lue qu'en partie.

## Ce que l'outil ne fait pas

Il ne modifie pas la partie, ne révèle pas les attributs cachés des autres clubs et ne
se branche pas sur le jeu en direct.
