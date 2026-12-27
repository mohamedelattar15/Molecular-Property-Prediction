# Molecular Property Prediction using Graph Neural Networks

**Projet 9 – Prédiction de propriétés moléculaires**

Projet académique de Deep Learning consacré à la représentation des molécules sous forme de graphes et à la comparaison de différentes architectures de Graph Neural Networks (GNN).

## 1. Présentation du projet

Une molécule peut être représentée sous forme de graphe :
- **Nœuds (Nodes)** : atomes (`x`).
- **Arêtes (Edges)** : liaisons chimiques (`edge_index`).

L'objectif est de développer et comparer quatre architectures GNN :
- **GCN** (Graph Convolutional Network)
- **GraphSAGE**
- **GAT** (Graph Attention Network)
- **GIN** (Graph Isomorphism Network)

Les performances sont comparées à une baseline classique de Machine Learning : **Molecular Fingerprints + Random Forest**.

## 2. Objectifs scientifiques

1. Comparer les performances des quatre architectures GNN sur des partitions identiques.
2. Étudier les mécanismes d'agrégation et les méthodes de *readout* (`mean`, `sum`, `max`).
3. Analyser l'influence de la profondeur du réseau et le phénomène de sur-lissage (*over-smoothing*).
4. Évaluer la généralisation sur des structures moléculaires inédites via un **scaffold split** (Bemis–Murcko).
5. Comparer les GNN à l'approche classique Random Forest + empreintes moléculaires.

Extensions envisageables après validation du pipeline principal : variantes *edge-aware* (`GINEConv`, `GATv2Conv`), Graph Transformer ou SchNet (géométrie 3D).

## 3. Jeux de données

| Dataset | Propriété | Tâche |
|---|---|---|
| **ESOL** | Solubilité moléculaire | Régression |
| FreeSolv | Énergie libre d'hydratation | Régression |
| BBBP | Perméabilité de la barrière hémato-encéphalique | Classification |
| Tox21 | Toxicité (multitâche) | Classification |
| QM9 | Propriétés quantiques | Régression |
| ogbg-molhiv | Activité moléculaire liée au VIH | Classification |

**Point de départ :** valider l'ensemble du pipeline sur **ESOL** avant d'étendre aux autres datasets. Les fichiers bruts téléchargés se trouvent dans `data/original/`.

## 4. Pipeline et protocole expérimental

### 4.1. Pipeline GNN

```text
data/original/ESOL.csv
       │
       ▼
Validation SMILES (RDKit) ──► Exclusion des SMILES invalides
       │
       ▼
Scaffold Split (Bemis–Murcko) ──► data/processed/splits.json
       │
       ▼
Graphes PyTorch Geometric (x, edge_index, y)
       │
       ├── GCN
       ├── GraphSAGE
       ├── GAT
       └── GIN
```

- La comparaison de base utilise les mêmes caractéristiques atomiques, `edge_index` et les mêmes partitions `train` / `val` / `test`. *(Les couches standards `GCNConv`, `SAGEConv` et `GINConv` n'exploitant pas `edge_attr`, les variantes avec attributs d'arêtes sont traitées séparément en extension.)*
- Pour la régression (ESOL), la normalisation de `y` (moyenne et écart-type) est calculée **uniquement sur `train`**, puis inversée avant le calcul des métriques.

### 4.2. Baseline Random Forest

La baseline génère des **Molecular Fingerprints** (Morgan) avec RDKit et réutilise **exactement le même `splits.json`** que les GNN pour garantir une comparaison équitable.

## 5. Organisation du repository

```text
molecular-property-prediction/
│
├── README.md
├── AGENTS.md
├── requirements.txt
├── .gitignore
├── datasets.ipynb              # Téléchargement initial des datasets
│
├── data/
│   ├── original/               # Données brutes téléchargées
│   └── processed/              # Partitions sauvegardées (splits.json)
│
├── src/
│   ├── data.py                 # Validation SMILES, scaffold split, graphes PyG, fingerprints
│   ├── utils.py                # Graines aléatoires, métriques, normalisation, sauvegarde
│   └── models/                 # Architectures GNN séparées par fichier
│       ├── __init__.py
│       ├── gcn.py
│       ├── graphsage.py
│       ├── gat.py
│       └── gin.py
│
├── train_gnn.py                # Entraînement GNN (--model gcn|graphsage|gat|gin)
├── train_rf.py                 # Entraînement Random Forest (mêmes splits)
├── compare.py                  # Agrégation multi-seeds, tableaux et graphiques
│
├── experiments/                # Résultats générés par run (non versionnés)
│   └── <model>/run_XXX/
│       ├── metrics.json
│       ├── predictions.csv
│       ├── training_log.csv
│       └── best_model.pt
│
└── tests/
    └── test_pipeline.py        # Tests unitaires du pipeline
```

## 6. Installation et exécution

### Environnement

Utiliser l'environnement virtuel `.venv` (Python 3.13, PyTorch, PyTorch Geometric, RDKit, Scikit-learn, Pandas, NumPy).  
Installer PyTorch séparément selon votre matériel (CPU/CUDA), puis les autres dépendances via `requirements.txt`.

### Entraînement

```bash
# Entraîner un GNN sur ESOL
python train_gnn.py --model gcn --dataset esol --seed 42 --layers 3 --pooling mean
python train_gnn.py --model graphsage --dataset esol --seed 42 --layers 3 --pooling mean
python train_gnn.py --model gat --dataset esol --seed 42 --layers 3 --pooling mean
python train_gnn.py --model gin --dataset esol --seed 42 --layers 3 --pooling mean

# Entraîner la baseline Random Forest sur les mêmes partitions
python train_rf.py --dataset esol --seed 42

# Comparer les résultats (multi-seeds, pooling, profondeur)
python compare.py
```

Ajouter `--tensorboard` à `train_gnn.py` pour enregistrer les courbes dans TensorBoard en complément de `training_log.csv`.

### Tests

```bash
pytest tests/test_pipeline.py
```

## 7. Évaluation et reproductibilité

| Tâche | Métriques |
|---|---|
| Régression | RMSE, MAE |
| Classification | ROC-AUC |

Pour garantir la fiabilité expérimentale :
- Partitions fixes (`data/processed/splits.json`) partagées entre tous les modèles.
- Graines aléatoires fixées par exécution (résultats finaux rapportés en **moyenne ± écart-type** sur plusieurs seeds).
- Sauvegarde isolée de chaque expérience dans `experiments/` (aucun écrasement).
- Sélection du meilleur modèle uniquement sur le jeu de validation ; le jeu de test n'est évalué qu'à la fin.
