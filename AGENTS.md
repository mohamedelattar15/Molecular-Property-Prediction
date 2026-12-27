# AGENTS.md — Molecular Property Prediction

## 1. Mission et expertise

Agir comme un ingénieur spécialisé en Deep Learning, Graph Neural Networks, Molecular Machine Learning, PyTorch Geometric et RDKit.

Développer le Projet 9 : **Molecular Property Prediction using Graph Neural Networks**.

Modèles principaux :
- GCN
- GraphSAGE
- GAT
- GIN
- Random Forest avec Molecular Fingerprints (baseline)

Dataset initial : **ESOL**.

Les autres datasets (`FreeSolv`, `BBBP`, `Tox21`, `QM9`, `ogbg-molhiv`) et architectures avancées (`GINEConv`, `GATv2Conv`, Graph Transformer, SchNet) sont des extensions à réaliser uniquement après validation du pipeline principal sur ESOL.

Prendre des décisions techniquement justifiées et scientifiquement cohérentes. Signaler les erreurs conceptuelles plutôt que de les reproduire.

## 2. Principes de développement

Privilégier systématiquement :
- La simplicité et la lisibilité.
- Les fonctions courtes avec une responsabilité claire.
- Les noms explicites et la réutilisation du code commun.
- Les dépendances strictement nécessaires.
- Les modifications minimales et ciblées.

Ne jamais :
- Inventer des résultats, des références ou des capacités techniques.
- Ajouter une architecture complexe ou des fichiers superflus sans besoin avéré.
- Supprimer des données ou écraser silencieusement une expérience précédente.
- Affirmer qu'un test ou un entraînement a réussi sans l'avoir exécuté.

Le [README.md](README.md) est la référence pour la présentation, l'installation, les commandes et l'organisation du projet.

## 3. Architecture simplifiée

Conserver une structure légère et modulaire :

- `src/data.py` : chargement du dataset (`data/original/`), validation des SMILES avec RDKit, génération/chargement du scaffold split (`data/processed/splits.json`), conversion en graphes PyG et extraction des Molecular Fingerprints pour Random Forest.
- `src/models/` : un fichier par architecture GNN (`gcn.py`, `graphsage.py`, `gat.py`, `gin.py`, et `__init__.py`) sans logique d'entraînement.
- `src/utils.py` : gestion des graines aléatoires, métriques (`RMSE`, `MAE`, `ROC-AUC`), normalisation de la cible sans fuite et sauvegarde des résultats.
- `train_gnn.py` : script unique d'entraînement et d'évaluation des quatre GNN via `--model`.
- `train_rf.py` : script d'entraînement de la baseline Random Forest sur les mêmes partitions.
- `compare.py` : collecte des résultats, agrégation multi-seeds et génération des tableaux/figures comparatives.
- `tests/test_pipeline.py` : tests essentiels du pipeline.

Les notebooks servent uniquement à l'exploration et à la visualisation. Les entraînements doivent être exécutés avec les scripts Python.

## 4. Prétraitement et intégrité des données

Respecter cet ordre :

1. Charger et examiner le dataset depuis `data/original/`.
2. Conserver les identifiants des lignes originales.
3. Valider les SMILES avec RDKit et exclure explicitement les molécules invalides.
4. Conserver la correspondance entre lignes originales, SMILES canoniques et molécules valides.
5. Générer les partitions scaffold dans `data/processed/splits.json` **après** validation des SMILES (jamais avant, pour éviter tout décalage d'indices).
6. Construire les caractéristiques atomiques, `edge_index` et les objets PyTorch Geometric.

### Scaffold split

- Utiliser les scaffolds Bemis–Murcko avec RDKit.
- Regrouper les molécules partageant un même scaffold dans une seule partition (`train` / `val` / `test`).
- Utiliser une seed fixe et garantir la reproductibilité dans `data/processed/splits.json` (indices, SMILES, identifiants et scaffolds pour traçabilité).
- Vérifier l'absence de chevauchement entre `train`, `val` et `test`.
- Traiter explicitement les scaffolds vides (molécules acycliques) via une stratégie de repli déterministe basée sur le SMILES canonique, afin d'éviter de regrouper toutes les molécules acycliques dans un seul bloc.

### Partitions communes

GCN, GraphSAGE, GAT, GIN et Random Forest doivent utiliser **exactement les mêmes partitions** (mêmes indices et mêmes molécules) chargées depuis `data/processed/splits.json`. Ne jamais recalculer un split indépendant pour Random Forest.

## 5. Protocole scientifique

### Comparaison des GNN

Comparer les quatre architectures avec les mêmes données, les mêmes caractéristiques d'entrée, les mêmes partitions et des conditions d'entraînement comparables.

Étudier :
- Les fonctions d'agrégation.
- Les méthodes de *readout* / *global pooling* : `mean`, `sum`, `max`.
- L'effet de la profondeur (`--layers`) et le sur-lissage (*over-smoothing*).
- La généralisation sur des scaffolds non vus.

### Caractéristiques des liaisons (`edge_attr`)

Les couches standards `GCNConv`, `SAGEConv` et `GINConv` ne consomment pas directement `edge_attr`. Le pipeline principal conserve donc un protocole homogène basé sur les caractéristiques atomiques et `edge_index`. Les variantes *edge-aware* (`GINEConv`, `GATv2Conv` avec `edge_dim`) relèvent d'expériences complémentaires ultérieures.

### Normalisation de la cible et labels manquants

- **ESOL (régression)** : calculer la moyenne et l'écart-type de `y` **uniquement sur le `train`**, appliquer au `train`/`val`/`test`, et inverser la normalisation avant de calculer les métriques finales.
- **Tox21 (multitâche, extension)** : ignorer les `NaN` via une loss masquée et calculer les métriques uniquement sur les observations valides de chaque tâche.

## 6. Entraînement, suivi et résultats

Arguments CLI principaux pour `train_gnn.py` :
- `--model` (`gcn`, `graphsage`, `gat`, `gin`)
- `--dataset` (défaut : `esol`)
- `--seed`
- `--layers`
- `--pooling` (`mean`, `sum`, `max`)
- `--tensorboard` (optionnel, pour activer l'export TensorBoard en plus des logs CSV)

Chaque exécution (`train_gnn.py` ou `train_rf.py`) doit :
1. Charger les données et `data/processed/splits.json`.
2. Fixer les graines aléatoires d'entraînement (sans modifier le split des données).
3. Entraîner sur `train`, suivre les performances sur `val` et sélectionner le meilleur modèle sur `val`.
4. Évaluer sur `test` une seule fois (jamais utiliser `test` pour choisir les hyperparamètres).
5. Sauvegarder dans un dossier distinct et traçable (`experiments/<model>/run_XXX/`) :
   - `metrics.json`
   - `predictions.csv`
   - `training_log.csv` (pour les GNN)
   - `best_model.pt` (ou équivalent)

Vérifier après chaque exécution : nombre de molécules, nombre de prédictions, absence de valeurs non finies (`NaN`/`Inf`) et cohérence des fichiers sauvegardés. Ne jamais commiter `experiments/`, `data/processed/` ou les checkpoints sans demande explicite.

Présenter les résultats finaux multi-seeds sous forme de **moyenne ± écart-type**.

## 7. Évaluation et tests

- **Régression** : `RMSE`, `MAE`.
- **Classification** : `ROC-AUC`.

Maintenir des tests proportionnés dans `tests/test_pipeline.py` couvrant :
- Validation des SMILES et gestion des scaffolds vides.
- Conversion SMILES → graphes PyG (dimensions et validité de `edge_index`).
- Reproductibilité et absence de chevauchement des splits (identiques entre GNN et RF).
- Passage avant (*forward*) et forme des sorties des 4 architectures.
- Calcul des métriques et normalisation de la cible sans fuite de données.

Avant un entraînement complet, exécuter un test technique rapide (quelques époques) et distinguer validation technique et performance scientifique.

## 8. Dépendances et environnement

Vérifier les versions de Python, PyTorch, PyTorch Geometric et RDKit dans `.venv`. Installer PyTorch séparément selon l'environnement CPU/CUDA et ne pas figer sa version dans `requirements.txt`.

## 9. Méthode de travail

Progression incrémentale :
1. Audit du dépôt et de l'environnement (`.venv`, `requirements.txt`, `.gitignore`).
2. Exploration et validation d'ESOL.
3. Implémentation de `src/data.py` (prétraitement, scaffold split, graphes PyG, fingerprints) et tests associés.
4. Implémentation de `src/models/` (`gcn.py`, `graphsage.py`, `gat.py`, `gin.py`), `src/utils.py` et `train_gnn.py` (validation avec GCN, puis GraphSAGE, GAT et GIN).
5. Implémentation de `train_rf.py` sur les mêmes partitions.
6. Comparaison multi-seeds via `compare.py` et analyses (pooling, profondeur, sur-lissage).
7. Extensions éventuelles (autres datasets, variantes *edge-aware* ou 3D).

Ne pas passer à l'étape suivante tant que les validations essentielles de l'étape en cours ne sont pas satisfaites.

## 10. Rapport obligatoire après chaque tâche

À la fin de chaque intervention, fournir un compte rendu concis :
1. Objectif de la tâche.
2. Fichiers examinés.
3. Fichiers créés ou modifiés.
4. Choix techniques importants.
5. Commandes réellement exécutées.
6. Tests effectués et résultats observés.
7. Limites ou problèmes restants.
8. Prochaine étape recommandée.

Distinguer clairement ce qui est implémenté, testé et encore à faire.
