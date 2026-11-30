import os
import sys
import unittest
import numpy as np
import torch
import cv2
import yaml
from PIL import Image

# Ensure project path
sys.path.insert(0, os.path.abspath("."))

from utils.seed import set_seed, get_device
from utils.metrics import (
    calculate_segmentation_metrics,
    calculate_classification_metrics,
    DiceLoss,
    CombinedSegmentationLoss
)
from utils.dataset_analysis import analyze_dataset
from preprocessing.normalization import normalize_intensity, percentile_clip
from preprocessing.wiener_filter import apply_wiener_filter, local_adaptive_wiener
from preprocessing.enhancement import enhance_mammogram, apply_clahe_enhancement
from segmentation.ukan import UKAN, KANLinear, build_ukan_from_config
from segmentation.inference import extract_lesion_roi, segment_and_crop
from classification.vit_model import VisionTransformerClassifier, build_vit_from_config
from classification.inference import classify_roi
from explainability.attention import compute_attention_rollout, extract_vit_attention
from explainability.visualization import create_attention_heatmap, overlay_attention_map
from run_pipeline import BreastCancerPipeline, run_smoke_test


class TestBreastCancerSuite(unittest.TestCase):

    def setUp(self):
        set_seed(42)
        self.device = get_device("auto")

    def test_01_config_loading(self):
        self.assertTrue(os.path.exists("config.yaml"))
        with open("config.yaml", "r") as f:
            cfg = yaml.safe_load(f)
        self.assertIn("project", cfg)
        self.assertIn("preprocessing", cfg)
        self.assertIn("segmentation", cfg)
        self.assertIn("classification", cfg)
        self.assertIn("roi_extraction", cfg)
        self.assertIn("explainability", cfg)

    def test_02_metrics_calculation(self):
        # 1. Segmentation metrics
        y_true = np.zeros((100, 100), dtype=np.uint8)
        y_pred = np.zeros((100, 100), dtype=np.float32)
        y_true[30:70, 30:70] = 1
        y_pred[30:70, 30:70] = 0.95 # Perfect overlap
        
        seg_m = calculate_segmentation_metrics(y_pred, y_true, threshold=0.5)
        self.assertAlmostEqual(seg_m["dice"], 1.0, places=3)
        self.assertAlmostEqual(seg_m["iou"], 1.0, places=3)
        self.assertAlmostEqual(seg_m["sensitivity"], 1.0, places=3)
        self.assertAlmostEqual(seg_m["specificity"], 1.0, places=3)

        # 2. Classification metrics
        targets = [0, 1, 0, 1, 0, 1]
        preds = [0, 1, 0, 1, 0, 1]
        probs = [0.1, 0.9, 0.2, 0.85, 0.05, 0.95]
        cls_m = calculate_classification_metrics(targets, preds, probs)
        self.assertEqual(cls_m["accuracy"], 1.0)
        self.assertEqual(cls_m["f1_score"], 1.0)
        self.assertEqual(cls_m["roc_auc"], 1.0)

    def test_03_normalization_and_wiener(self):
        test_img = np.random.uniform(10, 200, (128, 128)).astype(np.float32)
        norm_img = normalize_intensity(test_img, 0.0, 1.0)
        self.assertAlmostEqual(float(np.min(norm_img)), 0.0, places=4)
        self.assertAlmostEqual(float(np.max(norm_img)), 1.0, places=4)

        # Constant image edge case
        const_img = np.ones((50, 50), dtype=np.float32) * 42.0
        const_norm = normalize_intensity(const_img)
        self.assertEqual(float(np.max(const_norm)), 0.0)

        # Wiener filter
        wiener_out = apply_wiener_filter(norm_img, window_size=(5, 5))
        self.assertEqual(wiener_out.shape, (128, 128))
        self.assertTrue(0.0 <= np.min(wiener_out) and np.max(wiener_out) <= 1.0)

    def test_04_clahe_and_enhancement_pipeline(self):
        test_img = np.random.uniform(0.1, 0.9, (128, 128)).astype(np.float32)
        prep_dict = enhance_mammogram(test_img)
        self.assertIn("original", prep_dict)
        self.assertIn("wiener", prep_dict)
        self.assertIn("enhanced", prep_dict)
        self.assertEqual(prep_dict["enhanced"].shape, (128, 128))

    def test_05_ukan_segmentation_forward_backward(self):
        model = UKAN(in_channels=1, out_channels=1, init_features=8, grid_size=3, spline_order=2).to(self.device)
        x = torch.randn(2, 1, 128, 128, device=self.device, requires_grad=True)
        y = torch.randint(0, 2, (2, 1, 128, 128), device=self.device).float()

        loss_fn = CombinedSegmentationLoss()
        logits = model(x)
        self.assertEqual(logits.shape, (2, 1, 128, 128))

        total_loss, dice_l, bce_l = loss_fn(logits, y)
        self.assertFalse(torch.isnan(total_loss))
        total_loss.backward()
        self.assertIsNotNone(x.grad)

    def test_06_roi_extraction_and_fallback(self):
        # Case A: Lesion Present
        img = np.random.uniform(0, 1, (256, 256)).astype(np.float32)
        mask = np.zeros((256, 256), dtype=np.float32)
        mask[100:150, 100:150] = 0.9
        
        res = extract_lesion_roi(img, mask, threshold=0.5, min_area_pixels=20)
        self.assertTrue(res["roi_detected"])
        self.assertEqual(res["roi"].shape, (224, 224))
        self.assertIsNotNone(res["bounding_box"])

        # Case B: Empty Mask Fallback
        empty_mask = np.zeros((256, 256), dtype=np.float32)
        res_empty = extract_lesion_roi(img, empty_mask, threshold=0.5)
        self.assertFalse(res_empty["roi_detected"])
        self.assertEqual(res_empty["roi"].shape, (224, 224))
        self.assertEqual(res_empty["status_message"], "No reliable ROI was detected.")

    def test_07_vit_model_and_attention_hooks(self):
        vit = VisionTransformerClassifier(model_name="vit_base_patch16_224", num_classes=2, pretrained=False).to(self.device)
        dummy_in = torch.randn(2, 3, 224, 224, device=self.device)
        logits, attns = vit.forward_with_attention(dummy_in)

        self.assertEqual(logits.shape, (2, 2))
        self.assertEqual(len(attns), 12)
        self.assertEqual(attns[0].shape, (2, 12, 197, 197))

        # Classification inference
        dummy_roi = np.random.uniform(0, 1, (224, 224)).astype(np.float32)
        cls_out = classify_roi(dummy_roi, model=vit, device=self.device)
        self.assertIn(cls_out["predicted_class"], ["Benign", "Malignant"])
        self.assertTrue(0.0 <= cls_out["confidence"] <= 100.0)

    def test_08_explainability_rollout(self):
        # Mock attention matrices (12 layers, Batch=1, Heads=12, Tokens=197, Tokens=197)
        mock_attns = [torch.softmax(torch.randn(1, 12, 197, 197), dim=-1) for _ in range(12)]
        rollout_map = compute_attention_rollout(mock_attns, discard_ratio=0.9, head_reduction="mean")
        self.assertEqual(rollout_map.shape, (14, 14))
        self.assertTrue(0.0 <= np.min(rollout_map) and np.max(rollout_map) <= 1.0)

        # High-res overlay
        dummy_roi = np.random.uniform(0, 1, (224, 224)).astype(np.float32)
        heatmap = create_attention_heatmap(cv2.resize(rollout_map, (224, 224)))
        self.assertEqual(heatmap.shape, (224, 224, 3))

        overlay = overlay_attention_map(dummy_roi, cv2.resize(rollout_map, (224, 224)))
        self.assertEqual(overlay.shape, (224, 224, 3))

    def test_09_end_to_end_smoke_test(self):
        success = run_smoke_test("config.yaml")
        self.assertTrue(success)


    def test_10_dataset_analysis_and_leakage_detector(self):
        report = analyze_dataset(metadata_csv="non_existent.csv")
        self.assertEqual(report["status"], "missing")
        self.assertIn("not found", report["notes"])


if __name__ == "__main__":
    unittest.main()

