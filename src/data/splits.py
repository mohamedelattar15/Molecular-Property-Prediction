"""Generate the ESOL scaffold split once; load its source indices for all models."""

import argparse
import csv
import hashlib
import io
import json
import os
import random
from collections import defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from rdkit import Chem, rdBase
from rdkit.Chem.Scaffolds import MurckoScaffold


ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/delaney-processed.csv"
SPLITS = ROOT / "data/processed/splits.json"
FRACTIONS = {"train": 0.70, "validation": 0.15, "test": 0.15}


def build_split(seed=42, raw_path=RAW):
    content = raw_path.read_bytes()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""))
    by_structure = defaultdict(list)
    for index, row in enumerate(reader):
        smiles = row["smiles"]
        mol = Chem.MolFromSmiles(smiles.strip())
        if mol is None or not mol.GetNumAtoms():
            raise ValueError(f"Invalid molecule at source row {index + 1}")
        canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        by_structure[canonical].append({
            "source_index": index, "source_row": index + 1,
            "compound_id": row["Compound ID"], "smiles_raw": smiles,
            "canonical_smiles": canonical,
        })

    groups = defaultdict(list)
    for canonical, observations in by_structure.items():
        scaffold = MurckoScaffold.MurckoScaffoldSmiles(
            smiles=canonical, includeChirality=False
        )
        key = f"scaffold:{scaffold}" if scaffold else f"acyclic:{canonical}"
        for observation in observations:
            observation.update(scaffold=scaffold, group_key=key)
        groups[key].extend(observations)

    if len(groups) < len(FRACTIONS):
        raise ValueError("Too few independent groups for three partitions")
    total = sum(map(len, groups.values()))
    keys = sorted(groups)
    random.Random(seed).shuffle(keys)
    keys.sort(key=lambda key: len(groups[key]), reverse=True)
    partitions = {name: [] for name in FRACTIONS}
    for key in keys:
        destination = max(
            partitions, key=lambda name: total * FRACTIONS[name] - len(partitions[name])
        )
        partitions[destination].extend(groups[key])
    for observations in partitions.values():
        observations.sort(key=lambda row: row["source_index"])
    return {
        "seed": seed, "rdkit_version": rdBase.rdkitVersion,
        "method": "Bemis-Murcko without chirality; largest groups first, seeded ties, largest remaining absolute deficit",
        "empty_scaffold_policy": "acyclic: followed by canonical isomeric SMILES",
        "raw_sha256": hashlib.sha256(content).hexdigest(),
        "requested_fractions": FRACTIONS.copy(),
        "counts": {name: len(rows) for name, rows in partitions.items()},
        "actual_fractions": {name: len(rows) / total for name, rows in partitions.items()},
        "partitions": partitions,
    }


def save_split(split, path=SPLITS):
    """Publish a complete file exclusively, including during concurrent runs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temporary = Path(temp.name)
    try:
        temporary.write_text(json.dumps(split, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.link(temporary, path)
    finally:
        temporary.unlink()


def load_split_indices(path=SPLITS, raw_path=RAW):
    """Indices address rows of the original CSV in file order, starting at zero."""
    split = json.loads(path.read_text(encoding="utf-8"))
    content = raw_path.read_bytes()
    if hashlib.sha256(content).hexdigest() != split["raw_sha256"]:
        raise ValueError("Raw CSV fingerprint differs from the saved split")
    indices = {
        name: [row["source_index"] for row in split["partitions"][name]]
        for name in FRACTIONS
    }
    count = sum(1 for _ in csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
    if sorted(i for rows in indices.values() for i in rows) != list(range(count)):
        raise ValueError("Saved indices do not cover the raw observations exactly once")
    return indices


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    save_split(build_split(args.seed))
