# Molecular Property Prediction using Graph Neural Networks

**Projet 9 – Prédiction de propriétés moléculaires**

> Projet académique de Deep Learning portant sur l'apprentissage de représentations moléculaires à l'aide des réseaux de neurones sur graphes (Graph Neural Networks).

## 1. Présentation du projet

Les molécules possèdent une structure naturellement représentable sous forme de graphe, dans lequel :

- Les **nœuds (Nodes)** représentent les atomes.
- Les **arêtes (Edges)** représentent les liaisons chimiques.
- Les **caractéristiques** décrivent les propriétés des atomes et des liaisons.

L'objectif de ce projet est de développer et de comparer plusieurs architectures de Graph Neural Networks (GNN) pour prédire différentes propriétés chimiques à partir de la structure moléculaire.

Le projet vise également à comparer les performances des GNN avec une approche classique de Machine Learning basée sur les empreintes moléculaires (*Molecular Fingerprints*) et Random Forest.

## 2. Problématique

Comment exploiter la structure graphique des molécules pour apprendre des représentations pertinentes et prédire leurs propriétés chimiques ?

Le projet cherche notamment à répondre aux questions suivantes :

- Quelle architecture GNN offre les meilleures performances ?
- Quelle méthode d'agrégation des informations des voisins est la plus efficace ?
- Quel est l'effet de la profondeur du réseau sur les performances ?
- Les GNN surpassent-ils les méthodes classiques de Machine Learning ?
- Les modèles peuvent-ils généraliser à des structures moléculaires inconnues ?

## 3. Objectifs scientifiques

### 3.1. Implémentation des architectures GNN

Développer et comparer quatre architectures :

| Architecture | Principe |
|---|---|
| GCN | Graph Convolutional Network |
| GraphSAGE | Agrégation des caractéristiques des voisins |
| GAT | Graph Attention Network |
| GIN | Graph Isomorphism Network |

Les quatre architectures seront développées à partir d'un pipeline commun de préparation des données.

### 3.2. Étude des mécanismes d'agrégation

- Comparer différentes fonctions d'agrégation.
- Étudier les mécanismes de lecture globale (*Readout*).
- Analyser l'influence du nombre de couches.
- Étudier le phénomène de sur-lissage (*Over-smoothing*).

### 3.3. Comparaison avec une approche classique

Mettre en place une baseline :

**Molecular Fingerprints + Random Forest**

Cette approche permettra de comparer les méthodes classiques de Machine Learning avec les architectures de Deep Learning sur graphes.

### 3.4. Exploration d'architectures avancées

Explorer, en extension du travail principal :

- Graph Transformer.
- SchNet, une architecture exploitant la géométrie tridimensionnelle des molécules.

## 4. Jeux de données

Le projet s'appuie sur les jeux de données publics de MoleculeNet et d'autres benchmarks moléculaires.

| Dataset | Propriété étudiée | Type de tâche |
|---|---|---|
| ESOL | Solubilité moléculaire | Régression |
| FreeSolv | Énergie libre d'hydratation | Régression |
| BBBP | Perméabilité de la barrière hémato-encéphalique | Classification |
| Tox21 | Propriétés de toxicité | Classification |
| QM9 | Propriétés quantiques moléculaires | Régression |
| ogbg-molhiv | Activité moléculaire liée au VIH | Classification |

Le développement commencera avec ESOL afin de mettre en place et valider le pipeline expérimental avant de l'étendre aux autres datasets.

## 5. Architecture générale du système

Le projet repose sur une architecture modulaire avec une préparation des données partagée par les différentes architectures GNN.

### 5.1. Pipeline commun de préparation des données

```text
             Molecular Dataset
                     |
                     v
                SMILES Data
                     |
                     v
               RDKit Processing
                     |
          +----------+----------+
          |                     |
          v                     v
    Atom Features          Bond Features
          |                     |
          +----------+----------+
                     |
                     v
             Molecular Graph
                     |
                     v
             PyTorch Geometric
                 Dataset
                     |
          +----------+----------+
          |          |          |
          v          v          v
         GCN     GraphSAGE     GAT
          |          |          |
          +----------+----------+
                     |
                     v
                    GIN
                     |
                     v
              Predictions
                     |
                     v
                Evaluation
```

**Principe important :** les quatre architectures utilisent les mêmes données préparées, les mêmes caractéristiques moléculaires et les mêmes partitions d'entraînement, validation et test.

Les différences se situent dans les mécanismes internes d'apprentissage et d'agrégation des informations du graphe.

### 5.2. Pipeline de la baseline classique

```text
        Molecular Dataset
                |
                v
          SMILES / RDKit
                |
                v
       Molecular Fingerprints
                |
                v
           Random Forest
                |
                v
            Predictions
                |
                v
        Performance Comparison
```

### 5.3. Pipeline d'évaluation

Les résultats des différentes architectures seront centralisés afin de faciliter les comparaisons expérimentales.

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
        Tables and Visualizations
```

## 6. Préparation des données

La préparation des données constitue une étape commune aux quatre architectures GNN.

Elle comprend :

1. Chargement du dataset moléculaire.
2. Extraction des représentations SMILES.
3. Validation et traitement des molécules avec RDKit.
4. Extraction des caractéristiques atomiques.
5. Extraction des caractéristiques des liaisons chimiques.
6. Construction des graphes moléculaires.
7. Conversion au format PyTorch Geometric.
8. Création des partitions Train / Validation / Test.

Chaque molécule sera représentée par les principales informations suivantes :

| Élément | Représentation |
|---|---|
| Atomes | Node features (`x`) |
| Connexions | Edge index (`edge_index`) |
| Liaisons | Edge features (`edge_attr`) |
| Propriété cible | Target (`y`) |

Les caractéristiques et transformations seront conservées de manière cohérente pour les quatre architectures.

Les modèles nécessitant des informations supplémentaires, comme les coordonnées 3D utilisées par SchNet, disposeront d'une préparation spécifique.

## 7. Méthodologie expérimentale

Le développement suivra les étapes suivantes :

| Phase | Travail |
|---|---|
| 1 | Exploration et analyse des datasets |
| 2 | Prétraitement et construction des graphes |
| 3 | Implémentation de GCN |
| 4 | Implémentation de GraphSAGE, GAT et GIN |
| 5 | Développement de la baseline Random Forest |
| 6 | Entraînement et optimisation des modèles |
| 7 | Comparaison des architectures |
| 8 | Étude du sur-lissage et des mécanismes d'agrégation |
| 9 | Analyse des résultats et des limites |

Un découpage par *scaffold* sera utilisé pour mesurer la capacité de généralisation des modèles à des structures moléculaires différentes de celles observées pendant l'entraînement.

## 8. Évaluation des performances

Les métriques seront adaptées au type de prédiction.

| Type de tâche | Métriques |
|---|---|
| Régression | RMSE, MAE |
| Classification | ROC-AUC |

L'analyse portera sur :

- Les performances prédictives.
- La capacité de généralisation.
- La comparaison des architectures.
- L'influence des fonctions d'agrégation.
- L'effet de la profondeur des réseaux.
- Les erreurs et les limites des modèles.

## 9. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Langage principal |
| PyTorch | Développement des réseaux |
| PyTorch Geometric | Architectures GNN |
| RDKit | Manipulation des molécules |
| Scikit-learn | Random Forest et métriques |
| Pandas / NumPy | Manipulation des données |
| Matplotlib | Visualisation |
| MLflow / TensorBoard | Suivi des expériences |

## 10. Structure du repository

```text
molecular-property-prediction/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── configs/
│   └── experiment.yaml
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   └── 02_results_analysis.ipynb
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
│   │   ├── train.py
│   │   └── evaluate.py
│   │
│   └── utils/
│       ├── metrics.py
│       └── seed.py
│
├── scripts/
│   ├── prepare_data.py
│   ├── train.py
│   └── compare_models.py
│
├── experiments/
│   └── results/
│
├── reports/
│   ├── figures/
│   └── tables/
│
└── tests/
    ├── test_dataset.py
    └── test_models.py
```

## 11. Reproductibilité des expériences

Afin de garantir la fiabilité des résultats :

- Fixer les graines aléatoires.
- Utiliser les mêmes partitions de données pour les modèles comparés.
- Centraliser les hyperparamètres dans les fichiers de configuration.
- Enregistrer les métriques et les paramètres des expériences.
- Conserver les résultats des différentes architectures.
- Documenter les conditions d'entraînement et le matériel utilisé.

Le code sera versionné avec Git et accompagné d'un fichier `requirements.txt` et de scripts reproductibles.

## 12. Livrables attendus

Le projet devra fournir :

- Les scripts de préparation des données.
- Les implémentations des quatre architectures GNN.
- La baseline Molecular Fingerprints + Random Forest.
- Les scripts d'entraînement et d'évaluation.
- Les résultats expérimentaux et comparatifs.
- Les visualisations et tableaux d'analyse.
- Une analyse critique des performances et des limites.
- Un rapport scientifique.
- Une démonstration lors de la soutenance.

## 13. Résultat attendu

Le résultat final sera une étude expérimentale comparative permettant de comprendre comment différentes architectures de réseaux de neurones sur graphes apprennent les représentations moléculaires et prédisent leurs propriétés chimiques.

L'objectif est de déterminer les avantages et les limites de chaque architecture, notamment en matière de précision, de généralisation et de complexité, par rapport à une approche classique de Machine Learning.

---

**Domaine :** Deep Learning · Graph Neural Networks · Molecular Property Prediction

**Framework principal :** PyTorch / PyTorch Geometric

**Prétraitement moléculaire :** RDKit