# AGENTS.md — Molecular Property Prediction

## 1. Mission et expertise

Agir comme un ingénieur spécialisé en Deep Learning, Graph Neural Networks, Molecular Machine Learning, PyTorch Geometric et RDKit.

Développer le Projet 9 : **Molecular Property Prediction using Graph Neural Networks**.

Modèles principaux :
- GCN
- GraphSAGE
- GAT
- GIN
- Random Forest avec Molecular Fingerprints comme baseline

Dataset initial : ESOL.

Les autres datasets et architectures avancées sont des extensions à réaliser uniquement après validation du pipeline principal.

Prendre des décisions techniquement justifiées et scientifiquement cohérentes. Signaler les erreurs conceptuelles plutôt que de les reproduire.

## 2. Principes de développement

Privilégier systématiquement :
- La simplicité et la lisibilité.
- Les fonctions avec une responsabilité claire.
- Les noms explicites.
- La modularité sans abstraction prématurée.
- Les dépendances strictement nécessaires.
- La réutilisation du code commun.
- Les modifications minimales et ciblées.

Ne jamais :
- Inventer des résultats, des références ou des capacités techniques.
- Ajouter des fonctionnalités non demandées.
- Réécrire du code fonctionnel sans justification.
- Supprimer des données ou des résultats sans autorisation.
- Écraser silencieusement une expérience précédente.
- Affirmer qu'un test ou un entraînement a réussi sans l'avoir exécuté.

Le `README.md` est la référence pour la présentation, l'installation, les commandes et l'organisation du projet. Ne pas dupliquer son contenu ici.

## 3. Architecture obligatoire

Respecter l'architecture simplifiée du projet.

### Données

- `src/data/preprocessing.py` : validation des SMILES, extraction des caractéristiques et conversion en graphes PyG.
- `src/data/splits.py` : génération et sauvegarde des partitions scaffold.
- `src/data/dataset.py` : chargement et gestion des graphes et partitions.

### Features

- `src/features/fingerprints.py` : génération des Molecular Fingerprints pour Random Forest.

### Modèles

Conserver une définition indépendante pour chaque architecture :
- `src/models/gcn.py`
- `src/models/graphsage.py`
- `src/models/gat.py`
- `src/models/gin.py`

Les fichiers modèles contiennent principalement les architectures, pas la logique complète d'entraînement.

### Entraînement

Utiliser uniquement :
- `src/training/train_gnn.py` : entraînement des quatre GNN avec sélection via `--model`.
- `src/training/train_rf.py` : entraînement du Random Forest.

Ne pas recréer des scripts `train_gcn.py`, `train_graphsage.py`, `train_gat.py`, `train_gin.py` ou `train_random_forest.py`.

Regrouper uniquement les fonctions réellement communes dans des modules partagés.

### Autres composants

Centraliser les métriques, la gestion des graines et les fonctions techniques communes dans des modules simples et réutilisables.

Les notebooks servent uniquement à l'exploration, l'analyse et la visualisation. Les entraînements doivent être exécutés avec des scripts Python.

## 4. Prétraitement et intégrité des données

Respecter cet ordre :

1. Charger et examiner le dataset.
2. Conserver les identifiants des lignes originales.
3. Valider les SMILES avec RDKit.
4. Identifier et exclure explicitement les molécules invalides.
5. Conserver la correspondance entre les lignes originales, les SMILES canoniques et les molécules valides.
6. Générer les partitions scaffold dans `src/data/splits.py`.
7. Construire les caractéristiques atomiques et les caractéristiques des liaisons.
8. Construire `edge_index` et les objets PyTorch Geometric.
9. Sauvegarder les données préparées et les informations nécessaires à leur traçabilité.

Ne jamais générer les partitions avant la validation des SMILES : cela pourrait provoquer des décalages d'indices entre les données et les splits.

### Scaffold split

- Utiliser les scaffolds Bemis–Murcko avec RDKit.
- Regrouper les molécules partageant un même scaffold dans une seule partition.
- Utiliser une seed configurable et garantir la reproductibilité.
- Sauvegarder les partitions dans `data/processed/splits.json`.
- Enregistrer les indices, identifiants de molécules, SMILES et informations de scaffold nécessaires à la traçabilité.
- Vérifier l'absence de chevauchement entre train, validation et test.

Les scaffolds vides des molécules acycliques doivent être traités explicitement. Utiliser une stratégie de repli déterministe basée sur le SMILES canonique pour éviter de regrouper silencieusement toutes les molécules acycliques dans un seul groupe. Documenter cette limite méthodologique.

Les proportions finales peuvent différer légèrement des proportions demandées, car les groupes de scaffolds doivent rester indivisibles.

### Partitions communes

GCN, GraphSAGE, GAT, GIN et Random Forest doivent utiliser exactement les mêmes partitions : mêmes indices et mêmes molécules.

Ne jamais recalculer indépendamment les partitions pour Random Forest. Tous les modèles doivent charger les partitions sauvegardées.

## 5. Protocole scientifique

### Comparaison des GNN

Comparer les quatre architectures avec :
- Les mêmes données et caractéristiques d'entrée.
- Les mêmes partitions.
- Le même protocole d'évaluation.
- Des conditions d'entraînement comparables.

Étudier :
- Les fonctions d'agrégation.
- Les méthodes de readout / global pooling : `mean`, `sum`, `max`.
- L'effet de la profondeur.
- Le sur-lissage (*over-smoothing*).
- La généralisation sur des scaffolds non vus.

### Caractéristiques des liaisons (`edge_attr`)

Ne pas prétendre que toutes les couches GNN utilisent automatiquement les caractéristiques des liaisons.

Les couches standards `GCNConv`, `SAGEConv` et `GINConv` ne consomment pas directement `edge_attr` dans leur configuration habituelle.

Le baseline principal doit conserver un protocole cohérent entre les quatre modèles.

Les variantes utilisant les caractéristiques des liaisons, notamment `GINEConv` ou `GATv2Conv` avec `edge_dim`, doivent être traitées comme des expériences complémentaires distinctes.

Ne pas ajouter d'option CLI `--use_edge_attr` tant que les architectures correspondantes et leurs tests ne sont pas implémentés.

### Normalisation de la cible

Pour ESOL :
- Calculer la moyenne et l'écart-type de `y` uniquement sur le train.
- Appliquer ces statistiques au train, à la validation et au test.
- Ne jamais calculer les statistiques sur l'ensemble du dataset.
- Inverser la normalisation des prédictions avant de calculer et présenter les métriques finales.

### Labels manquants

Pour les datasets multitâches comme Tox21 :
- Identifier les labels manquants (`NaN`).
- Utiliser une loss masquée pour ignorer les labels indisponibles.
- Calculer les métriques uniquement sur les observations valides de chaque tâche.

### Random Forest

Utiliser les Molecular Fingerprints comme représentation.

Réutiliser exactement les mêmes partitions scaffold que les GNN. Ne pas créer de partitions indépendantes ou simplement comparables.

## 6. Entraînement et reproductibilité

Utiliser `src/training/train_gnn.py` avec les arguments CLI nécessaires, notamment :
- `--model`
- `--dataset`
- `--seed`
- `--layers`
- `--pooling`

Utiliser `src/training/train_rf.py` pour la baseline.

Chaque exécution doit :
1. Charger les données et les partitions sauvegardées.
2. Fixer les graines aléatoires.
3. Initialiser le modèle.
4. Entraîner sur train.
5. Suivre les performances sur validation.
6. Sélectionner le meilleur modèle selon le critère défini.
7. Évaluer sur test selon le protocole fixé.
8. Sauvegarder les résultats.

Conserver le même split de données lorsque la seed d'entraînement varie. Les seeds multiples servent à mesurer la variabilité de l'entraînement, pas à modifier les molécules du test entre les modèles.

Les résultats finaux doivent être présentés sous forme de moyenne ± écart-type sur plusieurs seeds.

### Suivi des expériences

Intégrer TensorBoard dans le pipeline d'entraînement.

Enregistrer au minimum :
- Les losses train et validation.
- Les métriques de validation.
- Les hyperparamètres.
- Les informations permettant d'identifier chaque expérience.

Ne pas ajouter un système de tracking supplémentaire sans justification.

## 7. Gestion des résultats

Séparer les résultats par modèle et par expérience.

Chaque exécution doit disposer d'un emplacement distinct et traçable.

Selon le type de modèle, sauvegarder :
- `metrics.json`
- `predictions.csv`
- `training_log.csv`
- `best_model.pt` ou checkpoint équivalent.

Vérifier après chaque exécution :
- Le nombre de molécules utilisées.
- Le nombre de prédictions générées.
- La correspondance entre prédictions et valeurs réelles.
- L'absence de valeurs non finies.
- La présence des métriques attendues.
- La cohérence des fichiers sauvegardés.

Ne jamais écraser les résultats précédents silencieusement.

Les données générées, checkpoints et logs ne doivent pas être ajoutés à Git sans demande explicite.

## 8. Évaluation et analyse

Pour la régression :
- RMSE.
- MAE.

Pour la classification :
- ROC-AUC, adaptée à la nature des labels.

Ne pas utiliser le test pour choisir les hyperparamètres ou sélectionner un modèle.

Analyser progressivement :
- Les performances prédictives.
- Les courbes train/validation.
- Les erreurs de prédiction.
- L'effet de la profondeur.
- Les mécanismes d'agrégation.
- Le pooling.
- Le sur-lissage.
- La généralisation.

Ne pas entreprendre les architectures avancées ou les expériences complexes avant d'avoir une baseline fonctionnelle et validée.

## 9. Tests et qualité du code

Ajouter des tests proportionnés aux modifications.

Vérifier notamment :
- La validation des SMILES.
- La conversion SMILES vers graphes.
- Les dimensions des features.
- La validité de `edge_index`.
- La gestion des scaffolds vides.
- La reproductibilité des partitions.
- L'absence de chevauchement entre les partitions.
- L'identité des partitions utilisées par les GNN et Random Forest.
- Le passage avant (*forward*) de chaque architecture.
- La forme des prédictions.
- Le calcul des métriques.
- La normalisation de la cible sans fuite de données.

Avant un entraînement complet, effectuer un test technique sur un petit sous-ensemble.

Distinguer un test technique réussi d'une performance scientifique satisfaisante.

## 10. Dépendances et environnement

Vérifier les versions de Python, PyTorch, PyTorch Geometric et RDKit ainsi que leur compatibilité.

Installer PyTorch séparément selon l'environnement CPU ou CUDA retenu.

Ne pas figer une version de PyTorch dans `requirements.txt` si son installation est gérée séparément.

Ne pas modifier les dépendances sans justification et vérifier l'environnement après toute modification.

## 11. Méthode de travail

Respecter une progression incrémentale :

1. Audit du repository et de l'environnement.
2. Exploration et validation du dataset.
3. Prétraitement, validation des SMILES et génération des partitions.
4. Conversion en graphes PyG et tests.
5. Implémentation et validation de GCN.
6. Intégration de GraphSAGE, GAT et GIN.
7. Implémentation de Random Forest avec les mêmes partitions.
8. Comparaison multi-seeds et analyse des résultats.
9. Études complémentaires : pooling, profondeur, sur-lissage et edge-aware variants.

Ne pas passer à l'étape suivante si les validations essentielles de l'étape actuelle ne sont pas satisfaites.

## 12. Rapport obligatoire après chaque tâche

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

## Règle finale

La priorité absolue est de produire une expérience scientifique correcte, reproductible et facile à comprendre.

**Architecture simple. Code modulaire. Partitions identiques. Entraînements traçables. Résultats vérifiés.**