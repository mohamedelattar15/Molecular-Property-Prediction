import csv
import hashlib
import json
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

from src.data.splits import RAW, ROOT, SPLITS, build_split, load_split_indices, save_split


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class ESOLSplitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.split = json.loads(SPLITS.read_text(encoding="utf-8"))
        cls.partitions = cls.split["partitions"]
        cls.audit = read_csv(ROOT / "reports/data_audit/smiles_validation.csv")

    def test_source_coverage_identity_and_hash(self):
        expected = "8c06a76f0c6487d29ab0f903e6a7a7139f189ab3c1178f159c8be8964602f189"
        self.assertEqual(hashlib.sha256(RAW.read_bytes()).hexdigest(), expected)
        self.assertEqual(self.split["raw_sha256"], expected)
        rows = sorted((r for part in self.partitions.values() for r in part),
                      key=lambda r: r["source_index"])
        self.assertEqual([r["source_index"] for r in rows], list(range(1128)))
        for i, (row, audited, raw) in enumerate(zip(rows, self.audit, read_csv(RAW), strict=True)):
            self.assertEqual(row["source_row"], i + 1)
            self.assertEqual(int(audited["source_row"]), i + 1)
            self.assertEqual(row["compound_id"], raw["Compound ID"])
            self.assertEqual(row["smiles_raw"], raw["smiles"])
            self.assertEqual(row["canonical_smiles"], audited["canonical_smiles"])
            self.assertEqual(raw["measured log solubility in mols per litre"], audited["measured_log_solubility"])

    def test_group_integrity_and_fallback(self):
        owners = defaultdict(set)
        structures = Counter()
        for name, rows in self.partitions.items():
            for row in rows:
                canonical = row["canonical_smiles"]
                mol = Chem.MolFromSmiles(canonical)
                core = MurckoScaffold.GetScaffoldForMol(mol)
                scaffold = Chem.MolToSmiles(core, isomericSmiles=False)
                key = f"scaffold:{scaffold}" if scaffold else f"acyclic:{canonical}"
                self.assertEqual(row["scaffold"], scaffold)
                self.assertEqual(row["group_key"], key)
                owners[key].add(name)
                owners[("canonical", canonical)].add(name)
                structures[canonical] += 1
        self.assertTrue(all(len(names) == 1 for names in owners.values()))
        self.assertEqual(Counter(structures.values()), {1: 1106, 2: 11})

    def test_distribution_and_common_loader(self):
        common = load_split_indices()
        self.assertEqual(self.split["requested_fractions"], {"train": .70, "validation": .15, "test": .15})
        for name, count in {"train": 790, "validation": 169, "test": 169}.items():
            indices = common[name]
            self.assertEqual(count, len(indices))
            self.assertEqual(count, self.split["counts"][name])
            self.assertEqual(count / 1128, self.split["actual_fractions"][name])
            # Both molecular graphs and fingerprints address the same raw row.
            self.assertEqual([self.audit[i]["compound_id"] for i in indices],
                             [r["compound_id"] for r in self.partitions[name]])

    def test_reproduction(self):
        self.assertEqual(build_split(self.split["seed"]), self.split)

    def test_existing_file_preserved_and_changed_source_rejected(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "split.json"
            save_split(self.split, path)
            original = path.read_bytes()
            with self.assertRaises(FileExistsError):
                save_split({}, path)
            self.assertEqual(path.read_bytes(), original)
            with self.assertRaisesRegex(ValueError, "fingerprint"):
                load_split_indices(path, raw_path=path)
