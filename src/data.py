"""Prétraitement moléculaire réutilisable : validation SMILES, scaffold split et graphes PyG."""

from __future__ import annotations

import json
import os
import random
from typing import Any

import numpy as np
import pandas as pd
import torch
from rdkit import Chem, RDLogger
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from torch_geometric.data import Data

RDLogger.DisableLog("rdApp.*")

ATOM_SYMBOLS = ["C", "N", "O", "S", "F", "Si", "P", "Cl", "Br", "I", "B"]
HYBRIDIZATIONS = [
    Chem.rdchem.HybridizationType.SP,
    Chem.rdchem.HybridizationType.SP2,
    Chem.rdchem.HybridizationType.SP3,
    Chem.rdchem.HybridizationType.SP3D,
    Chem.rdchem.HybridizationType.SP3D2,
]


def _one_hot(value: Any, choices: list[Any], include_other: bool = True) -> list[float]:
    vec = [1.0 if value == c else 0.0 for c in choices]
    if include_other:
        vec.append(1.0 if value not in choices else 0.0)
    return vec


def atom_features(atom: Chem.rdchem.Atom) -> list[float]:
    """Construit un vecteur de 36 caractéristiques atomiques pour un atome RDKit."""
    feats: list[float] = []
    feats.extend(_one_hot(atom.GetSymbol(), ATOM_SYMBOLS, include_other=True))
    feats.extend(_one_hot(min(atom.GetTotalDegree(), 6), [0, 1, 2, 3, 4, 5], include_other=True))
    feats.extend(_one_hot(atom.GetFormalCharge(), [-1, 0, 1], include_other=True))
    feats.extend(_one_hot(min(atom.GetTotalNumHs(), 4), [0, 1, 2, 3, 4], include_other=False))
    feats.extend(_one_hot(atom.GetHybridization(), HYBRIDIZATIONS, include_other=True))
    feats.append(float(atom.GetIsAromatic()))
    feats.append(float(atom.IsInRing()))
    return feats


def validate_and_clean_smiles(
    df: pd.DataFrame,
    smiles_col: str,
    target_cols: list[str],
    id_col: str | None = None,
    deduplicate: str | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Valide les SMILES avec RDKit, canonise et gère les doublons."""
    raw_rows = len(df)
    records = []
    invalid_count = 0

    for orig_idx, row in df.iterrows():
        raw_smi = str(row[smiles_col]).strip()
        mol = Chem.MolFromSmiles(raw_smi) if raw_smi and raw_smi != "nan" else None
        if mol is None:
            invalid_count += 1
            continue

        canon_smi = Chem.MolToSmiles(mol, canonical=True)
        rec: dict[str, Any] = {
            "orig_idx": int(orig_idx),
            "mol_id": str(row[id_col]) if id_col and id_col in df.columns else str(orig_idx),
            "smiles": row[smiles_col],
            "canon_smiles": canon_smi,
        }
        for col in target_cols:
            rec[col] = row[col]
        records.append(rec)

    clean_df = pd.DataFrame(records)
    duplicate_rows = int(clean_df["canon_smiles"].duplicated().sum())

    if deduplicate == "mean" and duplicate_rows > 0:
        agg_dict: dict[str, Any] = {
            "orig_idx": "first",
            "mol_id": "first",
            "smiles": "first",
            **{col: "mean" for col in target_cols},
        }
        clean_df = clean_df.groupby("canon_smiles", sort=False, as_index=False).agg(agg_dict)

    clean_df = clean_df.reset_index(drop=True)
    report = {
        "raw_rows": raw_rows,
        "invalid_smiles": invalid_count,
        "duplicate_smiles_detected": duplicate_rows,
        "final_molecules": len(clean_df),
        "target_nans": {col: int(clean_df[col].isna().sum()) for col in target_cols},
    }
    return clean_df, report


def get_scaffold(smiles: str) -> str:
    """Retourne le scaffold Bemis-Murcko, ou un repli déterministe basé sur le SMILES canonique."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"SMILES invalide lors du calcul de scaffold : {smiles}")
    canon_smiles = Chem.MolToSmiles(mol, canonical=True)
    scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
    return scaffold if scaffold else f"ACYCLIC::{canon_smiles}"


def scaffold_split(
    canon_smiles_list: list[str],
    frac: tuple[float, float, float] = (0.7, 0.15, 0.15),
    seed: int = 42,
) -> dict[str, Any]:
    """Découpe les indices en train/val/test par scaffold sans aucun chevauchement."""
    if len(frac) != 3 or min(frac) <= 0 or not np.isclose(sum(frac), 1.0):
        raise ValueError(f"Les proportions doivent sommer à 1.0, reçu {frac}")

    scaffolds: list[str] = [get_scaffold(s) for s in canon_smiles_list]
    groups: dict[str, list[int]] = {}
    for idx, scaf in enumerate(scaffolds):
        groups.setdefault(scaf, []).append(idx)

    rng = random.Random(seed)
    partitions = [[], [], []]
    # Répartir séparément les deux familles sans consulter les cibles.
    for acyclic in (False, True):
        blocks = [indices for key, indices in groups.items()
                  if key.startswith("ACYCLIC::") == acyclic]
        rng.shuffle(blocks)
        blocks.sort(key=len, reverse=True)
        sizes = [0, 0, 0]
        total = sum(map(len, blocks))
        for block in blocks:
            # Minimiser la hausse de l'erreur quadratique pondérée par la taille cible.
            def cost(i):
                goal = frac[i] * total
                return (2 * sizes[i] + len(block)) / goal

            destination = min(range(3), key=cost)
            partitions[destination].extend(block)
            sizes[destination] += len(block)

    train_idx, val_idx, test_idx = partitions
    n_total = len(scaffolds)
    assert set(train_idx).isdisjoint(val_idx)
    assert set(train_idx).isdisjoint(test_idx)
    assert set(val_idx).isdisjoint(test_idx)
    assert len(train_idx) + len(val_idx) + len(test_idx) == n_total

    return {
        "seed": seed,
        "frac": list(frac),
        "train": train_idx,
        "val": val_idx,
        "test": test_idx,
        "scaffolds": scaffolds,
    }


def mol_to_pyg_data(canon_smiles: str, target_values: list[float]) -> Data:
    """Convertit un SMILES canonique et sa cible en objet Data PyTorch Geometric."""
    mol = Chem.MolFromSmiles(canon_smiles)
    if mol is None:
        raise ValueError(f"SMILES invalide : {canon_smiles}")

    x = torch.tensor([atom_features(atom) for atom in mol.GetAtoms()], dtype=torch.float32)

    edges: list[tuple[int, int]] = []
    for bond in mol.GetBonds():
        u, v = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        edges.append((u, v))
        edges.append((v, u))

    if edges:
        edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous()
    else:
        edge_index = torch.empty((2, 0), dtype=torch.long)

    y = torch.tensor(target_values, dtype=torch.float32).unsqueeze(0)
    return Data(x=x, edge_index=edge_index, y=y)


def compute_morgan_fingerprints(
    canon_smiles_list: list[str],
    radius: int = 2,
    n_bits: int = 2048,
) -> np.ndarray:
    """Calcule les Morgan Fingerprints binaires pour la baseline Random Forest."""
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=n_bits)
    fps = []
    for smi in canon_smiles_list:
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            raise ValueError(f"SMILES invalide : {smi}")
        fps.append(gen.GetFingerprintAsNumPy(mol))
    return np.asarray(fps, dtype=np.float32)


def save_processed_dataset(
    out_dir: str,
    graphs: list[Data],
    clean_df: pd.DataFrame,
    splits: dict[str, Any],
    target_cols: list[str],
    report: dict[str, Any],
    dataset_name: str,
    task_type: str,
) -> None:
    """Sauvegarde les graphes, cibles, splits et rapports dans data/processed/."""
    if os.path.isdir(out_dir) and os.listdir(out_dir):
        raise FileExistsError(f"Prétraitement déjà présent dans {out_dir}")
    os.makedirs(out_dir, exist_ok=True)

    targets = torch.cat([g.y for g in graphs], dim=0)
    torch.save(graphs, os.path.join(out_dir, "graphs.pt"))
    torch.save(targets, os.path.join(out_dir, "targets.pt"))

    splits_payload = {
        "dataset": dataset_name,
        "task_type": task_type,
        "seed": splits["seed"],
        "frac": splits["frac"],
        "train": splits["train"],
        "val": splits["val"],
        "test": splits["test"],
        "orig_idx": clean_df["orig_idx"].tolist(),
        "mol_id": clean_df["mol_id"].tolist(),
        "canon_smiles": clean_df["canon_smiles"].tolist(),
        "scaffolds": splits["scaffolds"],
    }
    with open(os.path.join(out_dir, "splits.json"), "w", encoding="utf-8") as f:
        json.dump(splits_payload, f, indent=2)

    train_y = targets[splits["train"]]
    metadata = {
        "dataset": dataset_name,
        "task_type": task_type,
        "target_cols": target_cols,
        "num_molecules": len(graphs),
        "num_node_features": int(graphs[0].x.shape[1]),
        "split_sizes": {
            "train": len(splits["train"]),
            "val": len(splits["val"]),
            "test": len(splits["test"]),
        },
        "num_unique_scaffolds": len(set(splits["scaffolds"])),
        "train_target_mean": [float(v) for v in train_y.mean(dim=0).tolist()],
        "train_target_std": [float(v) for v in train_y.std(dim=0, unbiased=False).tolist()],
    }
    with open(os.path.join(out_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    report_row = {
        "dataset": dataset_name,
        "task_type": task_type,
        "raw_rows": report["raw_rows"],
        "invalid_smiles": report["invalid_smiles"],
        "duplicate_smiles_detected": report["duplicate_smiles_detected"],
        "final_molecules": report["final_molecules"],
        "train_size": len(splits["train"]),
        "val_size": len(splits["val"]),
        "test_size": len(splits["test"]),
        "target_nans": json.dumps(report["target_nans"]),
    }
    pd.DataFrame([report_row]).to_csv(os.path.join(out_dir, "preprocessing_report.csv"), index=False)
