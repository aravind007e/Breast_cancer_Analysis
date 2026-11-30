import os
import unittest
import pandas as pd
import numpy as np

DATA_DIR = os.path.abspath("data/processed")

class TestDatasetIntegrity(unittest.TestCase):

    def test_01_csv_files_exist(self):
        """Check all required split CSVs and metadata exist."""
        for fname in ["metadata.csv", "train.csv", "val.csv", "test.csv",
                      "verified_metadata.csv", "verified_train.csv", "verified_val.csv", "verified_test.csv"]:
            path = os.path.join(DATA_DIR, fname)
            self.assertTrue(os.path.exists(path), f"Missing dataset file: {path}")

    def test_02_patient_level_isolation_zero_leakage(self):
        """Verify strict patient quarantine: zero patient overlap between train, val, and test."""
        train_df = pd.read_csv(os.path.join(DATA_DIR, "train.csv"))
        val_df = pd.read_csv(os.path.join(DATA_DIR, "val.csv"))
        test_df = pd.read_csv(os.path.join(DATA_DIR, "test.csv"))

        train_patients = set(train_df["patient_id"].dropna().unique())
        val_patients = set(val_df["patient_id"].dropna().unique())
        test_patients = set(test_df["patient_id"].dropna().unique())

        overlap_train_val = train_patients.intersection(val_patients)
        overlap_train_test = train_patients.intersection(test_patients)
        overlap_val_test = val_patients.intersection(test_patients)

        self.assertEqual(len(overlap_train_val), 0, f"Patient leakage between Train and Val: {overlap_train_val}")
        self.assertEqual(len(overlap_train_test), 0, f"Patient leakage between Train and Test: {overlap_train_test}")
        self.assertEqual(len(overlap_val_test), 0, f"Patient leakage between Val and Test: {overlap_val_test}")

        total_unique = len(train_patients | val_patients | test_patients)
        self.assertEqual(total_unique, len(train_patients) + len(val_patients) + len(test_patients))
        print(f"\n   [Patient Quarantine Verified]: Train={len(train_patients)}, Val={len(val_patients)}, Test={len(test_patients)}, Total={total_unique}, Overlap=0")

    def test_03_label_mapping_and_class_balance(self):
        """Verify label mapping strictly maps to 0 (Benign) and 1 (Malignant)."""
        for fname in ["train.csv", "val.csv", "test.csv"]:
            df = pd.read_csv(os.path.join(DATA_DIR, fname))
            self.assertIn("label", df.columns)
            unique_labels = set(df["label"].unique())
            self.assertTrue(unique_labels.issubset({0, 1}), f"Invalid labels found in {fname}: {unique_labels}")
            
            # Check pathology text consistency if available
            if "pathology" in df.columns:
                benign_labels = df[df["pathology"].str.upper().str.contains("BENIGN")]["label"].unique()
                malignant_labels = df[df["pathology"].str.upper().str.contains("MALIGNANT")]["label"].unique()
                if len(benign_labels) > 0:
                    self.assertEqual(set(benign_labels), {0})
                if len(malignant_labels) > 0:
                    self.assertEqual(set(malignant_labels), {1})

    def test_04_record_counts_and_missing_values(self):
        """Verify exact record counts and ensure no missing labels or case_ids."""
        train_df = pd.read_csv(os.path.join(DATA_DIR, "train.csv"))
        val_df = pd.read_csv(os.path.join(DATA_DIR, "val.csv"))
        test_df = pd.read_csv(os.path.join(DATA_DIR, "test.csv"))
        meta_df = pd.read_csv(os.path.join(DATA_DIR, "metadata.csv"))

        self.assertEqual(len(train_df), 2501, f"Expected 2501 train scans, got {len(train_df)}")
        self.assertEqual(len(val_df), 541, f"Expected 541 val scans, got {len(val_df)}")
        self.assertEqual(len(test_df), 526, f"Expected 526 test scans, got {len(test_df)}")
        self.assertEqual(len(train_df) + len(val_df) + len(test_df), len(meta_df))

        for fname, df in [("train.csv", train_df), ("val.csv", val_df), ("test.csv", test_df)]:
            self.assertEqual(df["case_id"].isnull().sum(), 0, f"Null case_ids in {fname}")
            self.assertEqual(df["label"].isnull().sum(), 0, f"Null labels in {fname}")
            self.assertEqual(df["patient_id"].isnull().sum(), 0, f"Null patient_ids in {fname}")

if __name__ == "__main__":
    unittest.main()

