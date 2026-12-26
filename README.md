# Molecular Property Prediction using Graph Neural Networks

**Projet 9 – Prédiction de propriétés moléculaires**

Projet académique de Deep Learning consacré à la représentation des molécules sous forme de graphes et à la comparaison de différentes architectures de Graph Neural Networks (GNN).

## 1. Présentation du projet

Une molécule peut être représentée sous forme de graphe :

- **Nœuds (Nodes)** : atomes.
- **Arêtes (Edges)** : liaisons chimiques.
- **Features** : caractéristiques des atomes et des liaisons.

L'objectif est de développer et comparer quatre architectures GNN :

- Graph Convolutional Network (GCN)
- GraphSAGE
- Graph Attention Network (GAT)
- Graph Isomorphism Network (GIN)

Les performances seront également comparées à une approche classique de Machine Learning basée sur les Molecular Fingerprints et Random Forest.

## 2. Objectifs scientifiques

Le projet vise à étudier :

1. Les performances des différentes architectures GNN.
2. Les mécanismes d'agrégation des informations des voisins.
3. L'influence du nombre de couches sur les performances.
4. Le phénomène de sur-lissage (*Over-smoothing*).
5. La capacité de généralisation sur des structures moléculaires inconnues.
6. La différence entre les approches GNN et les méthodes classiques.

Des architectures avancées pourront être explorées en extension :
- Graph Transformer.
- SchNet, utilisant la géométrie tridimensionnelle des molécules.

## 3. Jeux de données

Le projet utilise des benchmarks moléculaires publics.

| Dataset | Propriété | Tâche |
|---|---|---|
| ESOL | Solubilité moléculaire | Régression |
| FreeSolv | Énergie libre d'hydratation | Régression |
| BBBP | Perméabilité de la barrière hémato-encéphalique | Classification |
| Tox21 | Toxicité | Classification |
| QM9 | Propriétés quantiques | Régression |
| ogbg-molhiv | Activité moléculaire liée au VIH | Classification |

**Premier objectif :** commencer avec ESOL pour développer et valider le pipeline avant de l'étendre aux autres datasets.

## 4. Architecture générale

Le projet adopte une architecture simple et modulaire.

### 4.1. Préparation commune des données

Les quatre architectures GNN utilisent le même pipeline de préparation.

```text
Molecular Dataset
       |
       v
     SMILES
       |
       v
 RDKit Processing
       |
       v
 Atom & Bond Features
       |
       v
 Molecular Graphs
       |
       v
 PyTorch Geometric
       |
       +--------+--------+--------+
       |        |        |        |
      GCN   GraphSAGE   GAT      GIN
       |        |        |        |
       +--------+--------+--------+
                |
                v
           Predictions
                |
                v
            Evaluation
```

Les modèles utilisent :
- Les mêmes molécules.
- Les mêmes caractéristiques atomiques et des liaisons.
- Les mêmes partitions train, validation et test.

Seul le mécanisme interne d'apprentissage varie selon l'architecture.

### 4.2. Baseline classique

```text
Molecular Dataset
       |
       v
     SMILES
       |
       v
      RDKit
       |
       v
Molecular Fingerprints
       |
       v
  Random Forest
       |
       v
   Predictions
```

La baseline possède son propre pipeline de représentation moléculaire.

### 4.3. Organisation des entraînements

Chaque modèle possède son propre script Python d'entraînement.

| Modèle | Script |
|---|---|
| GCN | `train_gcn.py` |
| GraphSAGE | `train_graphsage.py` |
| GAT | `train_gat.py` |
| GIN | `train_gin.py` |
| Random Forest | `train_random_forest.py` |

Les fonctions communes sont centralisées pour éviter de dupliquer le code.

Chaque modèle sauvegarde ses propres résultats dans un dossier indépendant.

## 5. Préparation des données

La préparation des données GNN est centralisée dans un pipeline commun.

Étapes :

1. Chargement du dataset.
2. Extraction des SMILES.
3. Validation des molécules avec RDKit.
4. Extraction des caractéristiques atomiques.
5. Extraction des caractéristiques des liaisons.
6. Construction des graphes moléculaires.
7. Conversion au format PyTorch Geometric.
8. Création des partitions Train / Validation / Test.

Représentation d'une molécule :

| Élément | Représentation |
|---|---|
| Atomes | `x` |
| Connexions | `edge_index` |
| Caractéristiques des liaisons | `edge_attr` |
| Valeur cible | `y` |

Les modèles utilisant des informations géométriques 3D, comme SchNet, nécessiteront un pipeline spécifique.

## 6. Organisation du repository

```text
molecular-property-prediction/
│
├── README.md
├── AGENTS.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_training_analysis.ipynb
│   └── 03_model_comparison.ipynb
│
├── src/
│   ├── data/
│   │   ├── preprocessing.py
│   │   └── dataset.py
│   │
│   ├── features/
│   │   └── fingerprints.py
│   │
│   ├── models/
│   │   ├── gcn.py
│   │   ├── graphsage.py
│   │   ├── gat.py
│   │   ├── gin.py
│   │   └── random_forest.py
│   │
│   ├── training/
│   │   ├── train_gcn.py
│   │   ├── train_graphsage.py
│   │   ├── train_gat.py
│   │   ├── train_gin.py
│   │   ├── train_random_forest.py
│   │   └── common.py
│   │
│   └── utils/
│       ├── metrics.py
│       └── seed.py
│
├── experiments/
│   ├── gcn/
│   ├── graphsage/
│   ├── gat/
│   ├── gin/
│   └── random_forest/
│
├── scripts/
│   ├── prepare_data.py
│   └── compare_models.py
│
├── reports/
│   ├── figures/
│   └── tables/
│
└── tests/
    ├── test_dataset.py
    └── test_models.py
```

## 7. Entraînement et gestion des résultats

Les entraînements sont exécutés indépendamment avec Python.

Exemples :

```bash
python -m src.training.train_gcn
python -m src.training.train_graphsage
python -m src.training.train_gat
python -m src.training.train_gin
python -m src.training.train_random_forest
```

Chaque dossier d'expérience contient ses propres résultats :

```text
experiments/
└── gcn/
    └── run_001/
        ├── metrics.json
        ├── predictions.csv
        ├── training_log.csv
        └── checkpoints/
            └── best_model.pt
```

Même organisation pour les autres modèles.

Contenu des fichiers :

| Fichier | Utilité |
|---|---|
| `metrics.json` | Métriques et paramètres de l'expérience |
| `predictions.csv` | Valeurs réelles et prédictions |
| `training_log.csv` | Loss train et validation par époque |
| `best_model.pt` | Meilleurs poids du modèle |

Chaque nouvelle expérience doit être conservée séparément pour éviter d'écraser les résultats précédents.

## 8. Notebooks Jupyter

Les notebooks sont réservés à l'exploration et à l'analyse.

| Notebook | Objectif |
|---|---|
| `01_data_exploration.ipynb` | Explorer les datasets et les molécules |
| `02_training_analysis.ipynb` | Étudier les courbes d'entraînement |
| `03_model_comparison.ipynb` | Comparer les performances et visualiser les résultats |

L'entraînement principal ne doit pas être dupliqué dans les notebooks.

## 9. Évaluation des modèles

Les métriques dépendent du type de tâche.

| Tâche | Métriques |
|---|---|
| Régression | RMSE, MAE |
| Classification | ROC-AUC |

L'analyse étudiera également :
- La généralisation sur des molécules inconnues.
- L'influence des mécanismes d'agrégation.
- L'effet de la profondeur du réseau.
- Les erreurs de prédiction.
- Le temps d'entraînement.

Un découpage par scaffold sera privilégié pour évaluer la généralisation à des structures moléculaires différentes.

## 10. Comparaison finale

Un script centralisé récupère les résultats des différents modèles.

```text
GCN Results
GraphSAGE Results
GAT Results
GIN Results
Random Forest Results
       |
       v
Metrics Collection
       |
       v
Comparative Analysis
       |
       v
Tables and Figures
```

Le tableau comparatif présente notamment :

| Model | RMSE | MAE | Training Time |
|---|---|---|---|
| GCN | — | — | — |
| GraphSAGE | — | — | — |
| GAT | — | — | — |
| GIN | — | — | — |
| Random Forest | — | — | — |

Les cellules seront renseignées uniquement avec les résultats réels des expériences.

## 11. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Langage principal |
| PyTorch | Deep Learning |
| PyTorch Geometric | Réseaux de neurones sur graphes |
| RDKit | Traitement moléculaire |
| Scikit-learn | Random Forest et métriques |
| NumPy / Pandas | Manipulation des données |
| Matplotlib | Visualisation |
| Jupyter | Exploration et analyse |

## 12. Reproductibilité et qualité expérimentale

Pour garantir la fiabilité des expériences :

- Fixer les graines aléatoires.
- Utiliser les mêmes partitions pour les modèles comparés.
- Enregistrer les paramètres des expériences.
- Conserver les résultats de chaque exécution.
- Documenter les conditions d'entraînement.
- Vérifier les données avant l'entraînement.
- Ne jamais présenter des résultats simulés comme des résultats réels.

## 13. Étapes de développement

| Phase | Travail |
|---|---|
| 1 | Exploration du dataset ESOL |
| 2 | Préparation des données et construction des graphes |
| 3 | Implémentation et validation de GCN |
| 4 | Implémentation de GraphSAGE, GAT et GIN |
| 5 | Implémentation de Random Forest |
| 6 | Entraînement et évaluation |
| 7 | Comparaison des modèles |
| 8 | Analyse des agrégations et du sur-lissage |
| 9 | Rapport et soutenance |

## 14. Livrables attendus

- Pipeline de préparation des données.
- Implémentations des quatre architectures GNN.
- Baseline Random Forest.
- Scripts d'entraînement indépendants.
- Résultats séparés par modèle.
- Analyse comparative et visualisations.
- Rapport scientifique.
- Démonstration pour la soutenance.

## 15. Résultat attendu

Le projet doit fournir une étude expérimentale reproductible permettant de comparer les architectures GNN et une approche classique de Machine Learning pour la prédiction de propriétés moléculaires.

La priorité est de produire des résultats fiables, interprétables et scientifiquement justifiés, avec un code simple à comprendre et à modifier.

---

**Domaine :** Deep Learning · Graph Neural Networks · Molecular Property Prediction

**Framework principal :** PyTorch / PyTorch Geometric

**Prétraitement moléculaire :** RDKit

**Dataset initial :** ESOL

**Organisation :** Entraînements Python indépendants · Résultats séparés · Analyse Jupyter