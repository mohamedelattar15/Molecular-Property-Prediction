# Audit chimique ESOL

RDKit 2026.09.3 a validé 1128 SMILES sur 1128. Après retrait des espaces périphériques sur une copie (212 observations concernées), la canonicalisation isomérique produit 1117 chaînes distinctes.

11 groupes partagés réunissent 22 observations. Les mesures diffèrent dans 6 groupes. Le tableau donne le maximum moins le minimum du log de solubilité mesuré.

| Lignes source | Compound ID | Cibles | Écart |
|---|---|---|---:|
| 234 / 277 | mannitol / Sorbitol | 0.06 / 1.09 | 1.03 |
| 233 / 656 | Epiandrosterone / Androsterone | -4.16 / -4.402 | 0.242 |
| 148 / 780 | Amobarbital / 5-Ethyl-5-(3-methylbutyl)barbital | -2.468 / -2.658 | 0.190 |
| 214 / 977 | eucalyptol / 1,8-Cineole | -1.64 / -1.74 | 0.10 |
| 702 / 826 | probarbital / 5-Ethyl-5-isopropylbarbituric acid | -2.21 / -2.148 | 0.062 |
| 704 / 823 | Metronidazole / Metranidazole | -1.22 / -1.26 | 0.04 |
| 223 / 555 | 2-bromonaphthalene / 2-Bromonapthalene | -4.4 / -4.4 | 0.0 |
| 261 / 501 | Dialifor / Dialifos | -6.34 / -6.34 | 0.00 |
| 324 / 466 | phenobarbital / 5-Ethyl-5-phenylbarbital | -2.322 / -2.322 | 0.000 |
| 451 / 1020 | DDD / P,P'-DDD | -7.2 / -7.2 | 0.0 |
| 681 / 1070 | Guaiacol / o-Methoxyphenol | -1.96 / -1.96 | 0.00 |

Les cinq paires signalées (214/977, 234/277, 451/1020, 681/1070, 704/823) ont chacune des chaînes brutes différentes, des chaînes identiques après retrait des espaces périphériques et le même SMILES canonique au sein de la paire.

Les groupes décrivent les structures telles qu’encodées. La stéréochimie absente du SMILES reste indéterminée. Aucune standardisation des sels, charges ou tautomères. Un écart de cible mérite examen et ne suffit pas à établir une erreur de mesure.

Les deux CSV de sortie ont été relus. Les 1 128 lignes conservent leur identifiant, leur SMILES brut et leur cible exacte. Le SHA-256 du fichier source avant et après audit est 8c06a76f0c6487d29ab0f903e6a7a7139f189ab3c1178f159c8be8964602f189.
