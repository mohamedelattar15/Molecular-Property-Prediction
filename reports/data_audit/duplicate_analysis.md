# Analyse des groupes canoniques ESOL

Les 22 observations correspondent à 11 paires. Les six paires dont les cibles diffèrent présentent au modèle une même représentation canonique associée à deux valeurs de log-solubilité. L’écart mesure cette dispersion. Il ne permet pas d’en déterminer la cause.

## Lecture des résultats

Chaque numéro désigne une observation du CSV brut, à partir de 1 après l’en-tête. La cible est reproduite avec sa précision d’origine. L’écart est calculé en arithmétique décimale par maximum moins minimum. Les identifiants et les mesures ont été contrôlés ligne par ligne contre le fichier brut. Les SMILES bruts et canoniques figurent dans le CSV compagnon.

RDKit 2026.09.3 a relu les SMILES après retrait des seuls espaces périphériques et vérifié le SMILES canonique isomérique de chaque observation. Les indices atomiques commencent à 0 dans la molécule relue depuis le SMILES **canonique**. La recherche utilise FindMolChiralCenters avec includeUnassigned=True et useLegacyImplementation=False, complétée par FindPotentialStereo. Aucun centre assigné ni élément de stéréochimie de double liaison détecté dans ces 11 représentations. Les sites signalés sont des sites tétraédriques potentiels. Leur nombre ne mesure pas le nombre de configurations physiquement accessibles.

L’égalité canonique est vérifiée pour chaque paire. Les interprétations des noms sont des hypothèses fondées sur les identifiants et les graphes du fichier. Les conditions de mesure, les lots, les références d’identité et les stéréochimies réelles restent à documenter. Aucune standardisation supplémentaire des sels, des tautomères ou de la stéréochimie.

Politique commune proposée pour les 11 paires : conserver chaque observation, son identifiant et sa cible, et maintenir chaque paire dans une même partition. Le tableau précise le suivi propre à chaque paire.

## Six paires avec des cibles différentes

| Observation A (cible) | Observation B (cible) | Écart | Chaînes égales après retrait des espaces | Indices des centres non assignés | Interprétation proposée | Suivi recommandé |
|---|---|---:|---|---|---|---|
| 234 · mannitol (0.06) | 277 · Sorbitol (1.09) | 1.03 | oui | 2, 4, 6, 8 | Noms distincts compatibles avec des configurations différentes sur la même chaîne. Quatre sites sont indéterminés. | Priorité élevée pour la vérification des structures stéréospécifiques et de la provenance des cibles. |
| 233 · Epiandrosterone (-4.16) | 656 · Androsterone (-4.402) | 0.242 | non | 1, 4, 5, 8, 10, 14, 16 | Les noms suggèrent une distinction stéréochimique que les sept sites non assignés ne permettent pas de résoudre. | Priorité élevée pour la consultation des structures sources stéréospécifiques. Conserver les deux identités déclarées. |
| 148 · Amobarbital (-2.468) | 780 · 5-Ethyl-5-(3-methylbutyl)barbital (-2.658) | 0.190 | non | aucun | Synonymie probable entre nom court et nom descriptif. | Vérifier en priorité la provenance des deux mesures. |
| 214 · eucalyptol (-1.64) | 977 · 1,8-Cineole (-1.74) | 0.10 | oui | 1, 4 | Synonymie plausible. Le graphe bicyclique comporte deux sites potentiels non assignés. | Vérifier les identifiants de référence et les conditions de mesure. Éviter de déduire un nombre de stéréoisomères des deux sites. |
| 702 · probarbital (-2.21) | 826 · 5-Ethyl-5-isopropylbarbituric acid (-2.148) | 0.062 | non | aucun | Synonymie probable entre nom court et nom descriptif. | Conserver la précision originale et rechercher la provenance des valeurs si leur écart est interprété. |
| 704 · Metronidazole (-1.22) | 823 · Metranidazole (-1.26) | 0.04 | oui | aucun | Variante orthographique probable. Les deux chaînes nettoyées encodent le même groupe nitro. | Signaler la variante de nom et garder les deux valeurs mesurées. |

## Cinq paires avec des cibles égales

| Observation A (cible) | Observation B (cible) | Écart | Chaînes égales après retrait des espaces | Indices des centres non assignés | Interprétation proposée | Suivi recommandé |
|---|---|---:|---|---|---|---|
| 223 · 2-bromonaphthalene (-4.4) | 555 · 2-Bromonapthalene (-4.4) | 0.0 | non | aucun | Variante orthographique probable dans le second identifiant. | Signaler la variante de nom et la répétition de cible lors du décompte des observations. |
| 261 · Dialifor (-6.34) | 501 · Dialifos (-6.34) | 0.00 | non | 9 | Alias possibles. La cible commune laisse ouverte la configuration du centre non assigné. | Vérifier la nomenclature et la spécification stéréochimique avant toute assimilation des substances. |
| 324 · phenobarbital (-2.322) | 466 · 5-Ethyl-5-phenylbarbital (-2.322) | 0.000 | non | aucun | Synonymie probable entre nom court et nom descriptif. | Conserver les deux références et signaler le poids double de cette représentation. |
| 451 · DDD (-7.2) | 1020 · P,P'-DDD (-7.2) | 0.0 | oui | aucun | Alias probable entre une désignation abrégée et une désignation plus précise. | Garder les deux libellés et vérifier la portée du nom abrégé si une identification externe devient nécessaire. |
| 681 · Guaiacol (-1.96) | 1070 · o-Methoxyphenol (-1.96) | 0.00 | oui | aucun | Synonymie probable entre nom usuel et nom descriptif. | Conserver les deux libellés et signaler la répétition de la cible. |

Les 11 paires présentent des chaînes brutes différentes. Cinq deviennent égales dès le retrait des espaces. Pour les six autres, il faut passer à la représentation canonique pour constater l’égalité. Aucune des cibles n’a été agrégée. Le fichier brut conserve son SHA-256 : `8c06a76f0c6487d29ab0f903e6a7a7139f189ab3c1178f159c8be8964602f189`.

## Protocole de partitionnement proposé

1. Construire une table de correspondance entre chaque numéro source et son SMILES canonique isomérique. Garder ensemble toutes les observations d’une même clé canonique.
2. Calculer une seule fois le scaffold Bemis–Murcko de chaque clé canonique distincte. Utiliser une clé de groupe préfixée par « scaffold » pour les scaffolds non vides. Pour un scaffold vide, utiliser une clé distincte préfixée par « acyclique », suivie du SMILES canonique. Ce repli garantit le regroupement des représentations identiques mais des analogues acycliques différents peuvent se retrouver dans des partitions différentes.
3. Affecter chaque groupe entier à train, validation ou test avec une graine de partition fixe. Viser les proportions en nombre d’observations en gardant les groupes indivisibles. Propager cette affectation à tous les numéros source du groupe.
4. Avant tout entraînement, vérifier la couverture exacte des 1 128 numéros source, leur affectation unique, la disjonction des clés canoniques et des scaffolds non vides entre partitions, et l’affectation commune des deux membres de chacune des 11 paires.
5. Sauvegarder une seule affectation avec les identifiants, clés canoniques et clés de groupe. Les quatre GNN et le Random Forest chargeront cette même affectation, indépendante des graines d’entraînement. Le calcul et l’enregistrement des partitions relèvent d’une étape ultérieure.
