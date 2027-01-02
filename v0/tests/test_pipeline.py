"""Tests essentiels du pipeline de données (src/data.py) et des modèles (src/models/)."""

import json
import os

import pandas as pd
import pytest
import torch
from torch_geometric.data import Batch

from v0.src.data import (
    compute_morgan_fingerprints,
    get_scaffold,
    mol_to_pyg_data,
    scaffold_split,
    validate_and_clean_smiles,
)
from v0.src.models import GAT, GCN, GIN, GraphSAGE


def test_validate_and_clean_smiles_filters_invalid_and_deduplicates():
    df = pd.DataFrame(
        {
            "id": ["m1", "m2", "m3", "m4"],
            "smiles": ["CCO", "OCC", "INVALID_SMI", "c1ccccc1"],
            "y": [1.0, 3.0, 0.0, -2.0],
        }
    )
    preserved, _ = validate_and_clean_smiles(df, "smiles", ["y"], id_col="id")
    assert preserved["orig_idx"].tolist() == [0, 1, 3]
    assert preserved["y"].tolist() == [1.0, 3.0, -2.0]
    clean_df, report = validate_and_clean_smiles(
        df, smiles_col="smiles", target_cols=["y"], id_col="id", deduplicate="mean"
    )
    assert report["raw_rows"] == 4
    assert report["invalid_smiles"] == 1
    assert report["duplicate_smiles_detected"] == 1
    assert report["final_molecules"] == 2
    assert len(clean_df) == 2
    assert clean_df.loc[clean_df["canon_smiles"] == "CCO", "y"].iloc[0] == 2.0


def test_acyclic_scaffold_fallback_is_deterministic_and_distinct():
    s1 = get_scaffold("CCO")
    s2 = get_scaffold("CCCC")
    assert s1.startswith("ACYCLIC::")
    assert s2.startswith("ACYCLIC::")
    assert s1 != s2
    assert s1 == get_scaffold("OCC")


def test_scaffold_split_reproducible_and_disjoint():
    smiles = [
        "c1ccccc1",
        "Cc1ccccc1",
        "c1ccncc1",
        "CCO",
        "CCC",
        "CCCC",
        "CC(=O)O",
        "c1ccc2ccccc2c1",
        "CCN",
        "C1CCCCC1",
    ]
    sp1 = scaffold_split(smiles, frac=(0.8, 0.1, 0.1), seed=42)
    sp2 = scaffold_split(smiles, frac=(0.8, 0.1, 0.1), seed=42)
    assert sp1["train"] == sp2["train"]
    assert sp1["val"] == sp2["val"]
    assert sp1["test"] == sp2["test"]

    train_set, val_set, test_set = set(
        sp1["train"]), set(sp1["val"]), set(sp1["test"])
    assert train_set.isdisjoint(val_set)
    assert train_set.isdisjoint(test_set)
    assert val_set.isdisjoint(test_set)
    assert len(train_set | val_set | test_set) == len(smiles)


def test_mol_to_pyg_data_and_single_atom():
    g_eth = mol_to_pyg_data("CCO", [1.5])
    assert g_eth.x.shape == (3, 36)
    assert g_eth.edge_index.shape == (2, 4)
    assert g_eth.y.shape == (1, 1)

    g_atom = mol_to_pyg_data("C", [0.0])
    assert g_atom.x.shape == (1, 36)
    assert g_atom.edge_index.shape == (2, 0)


def test_morgan_fingerprints_shape():
    fps = compute_morgan_fingerprints(
        ["CCO", "c1ccccc1"], radius=2, n_bits=1024)
    assert fps.shape == (2, 1024)


@pytest.mark.parametrize("cls", [GCN, GraphSAGE, GAT, GIN])
@pytest.mark.parametrize("pooling", ["mean", "sum", "max"])
def test_gnn_classes_forward_shape(cls, pooling):
    batch = Batch.from_data_list(
        [mol_to_pyg_data("CCO", [1.0]), mol_to_pyg_data("c1ccccc1", [2.0])])
    model = cls(in_channels=36, hidden_channels=32,
                out_channels=1, num_layers=2, pooling=pooling)
    model.eval()
    out = model(batch.x, batch.edge_index, batch.batch)
    assert out.shape == (2, 1)
    assert torch.isfinite(out).all()


def test_esol_processed_outputs_integrity():
    out_dir = os.path.join("data", "processed", "regression", "esol")
    if not os.path.exists(out_dir):
        pytest.skip("Prétraitement ESOL absent")
    graphs = torch.load(os.path.join(out_dir, "graphs.pt"), weights_only=False)
    targets = torch.load(os.path.join(
        out_dir, "targets.pt"), weights_only=False)
    with open(os.path.join(out_dir, "splits.json"), encoding="utf-8") as f:
        splits = json.load(f)

    assert len(graphs) == targets.shape[0] == len(splits["canon_smiles"])
    assert torch.isfinite(targets).all()
    raw = pd.read_csv("data/original/regression/ESOL.csv")
    assert splits["orig_idx"] == list(range(1128))
    assert splits["mol_id"] == raw["Compound ID"].tolist()
    measured = raw["measured log solubility in mols per litre"]
    assert torch.equal(targets.flatten(), torch.tensor(
        measured.values, dtype=torch.float32))
    assert torch.equal(targets, torch.cat([graph.y for graph in graphs]))
    assert len(set(splits["canon_smiles"])) == 1117
    rebuilt = scaffold_split(splits["canon_smiles"], seed=42)
    owners = {}
    for name, fraction in zip(("train", "val", "test"), (0.7, 0.15, 0.15)):
        indices = splits[name]
        assert indices == rebuilt[name]
        assert abs(len(indices) - fraction * len(raw)) <= 1
        keys = [rebuilt["scaffolds"][i] for i in indices]
        assert abs(sum(key.startswith("ACYCLIC::")
                   for key in keys) / len(keys) - 317/1128) < 0.01
        for key in keys:
            assert owners.setdefault(key, name) == name
    assert len(set(splits["train"]) & set(splits["val"])) == 0
    assert len(set(splits["train"]) & set(splits["test"])) == 0
    assert len(set(splits["val"]) & set(splits["test"])) == 0
