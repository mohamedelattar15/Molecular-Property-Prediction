# Partitionnement ESOL par scaffold

Les 1 128 observations du fichier brut sont affectées une fois chacune. Les indices de chargement commencent à 0 et les numéros d’observation source à 1 après l’en-tête.

| Partition | Objectif | Observations | Part réelle | Groupes indépendants selon la clé retenue | Observations à scaffold vide |
|---|---:|---:|---:|---:|---:|
| Train | 70 % | 790 | 70,0355 % | 246 | 109 |
| Validation | 15 % | 169 | 14,9823 % | 169 | 106 |
| Test | 15 % | 169 | 14,9823 % | 169 | 102 |

## Construction

RDKit 2026.09.3 valide chaque SMILES après retrait des espaces périphériques sur une copie. Les observations restent rattachées à leur SMILES brut et à leur identifiant. Le calcul du scaffold Bemis–Murcko intervient une fois par SMILES canonique isomérique distinct. La clé de scaffold omet la chiralité pour maintenir ensemble les variantes d’un même squelette. Pour un scaffold vide, la clé de repli est le SMILES canonique isomérique précédé du préfixe `acyclic:`. Cette règle maintient ensemble les représentations acycliques identiques, mais deux analogues acycliques de structures proches peuvent appartenir à des partitions différentes.

Les 584 groupes indivisibles sont ordonnés par taille décroissante. Un mélange des clés initialement triées, avec la graine 42, départage les groupes de même taille. Chaque groupe rejoint la partition ayant le plus grand déficit en nombre d’observations par rapport à sa cible. À déficit égal, l’ordre est train, validation, test. Les cibles de solubilité n’interviennent pas. Les effectifs théoriques de 789,6, 169,2 et 169,2 imposent un arrondi.

## Portée scientifique

Cette règle concentre les grands groupes dans le train, notamment les 254 observations du scaffold benzénique. Dans cette affectation, chaque groupe de validation et de test comporte une seule observation. L’évaluation portera donc sur les groupes représentés une seule fois dans ESOL, avec une proportion d’acycliques plus élevée que dans le train. Les scores devront être interprétés dans ce contexte.

Les 11 paires canoniques sont conservées intégralement dans le train, chacune avec ses identifiants et mesures d’origine. Six présentent des cibles discordantes pour une même représentation. Elles contribuent chacune deux observations à l’entraînement. L’écart maximal atteint 1,03 pour mannitol et Sorbitol. Les données disponibles laissent ouverte l’origine des écarts, y compris la distinction de stéréochimies non encodées. Les fichiers d’audit antérieurs conservent le détail par paire.

## Réutilisation et contrôles

Le point d’entrée commun `load_split_indices()` lit `data/processed/splits.json`, vérifie l’empreinte du CSV et la couverture de ses indices, puis renvoie les trois listes. Les futurs jeux de graphes et de fingerprints devront conserver la correspondance avec l’indice source. Les cinq modèles réutiliseront ce fichier, y compris lors d’un changement de graine d’entraînement.

La génération a été exécutée avec `.\.venv\Scripts\python.exe -B -m src.data.splits --seed 42`. La commande `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v` a réussi les cinq tests. Les contrôles portent sur la couverture et les identités, les cibles du CSV face à l’audit, les 11 paires canoniques, les scaffolds recalculés, le repli, les proportions, le chargement commun et la reproduction intégrale du manifeste. La protection contre l’écrasement et le refus d’un fichier source d’empreinte différente ont aussi été testés.

SHA-256 du CSV brut vérifié contre l’audit initial : `8c06a76f0c6487d29ab0f903e6a7a7139f189ab3c1178f159c8be8964602f189`.
