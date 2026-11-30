import os
import sys
import time
import unittest
import numpy as np
import torch
import cv2

PROJECT_ROOT = os.path.abspath(".")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.config import (
    UKAN_V6_PATH, VIT_V6_PATH, EXPECTED_MD5, verify_file_md5,
    SEGMENTATION_INPUT_SIZE, CLASSIFIER_CROP_SIZE
)
from app.preprocessing import preprocess_mammogram_full
from app.inference import (
    load_v6_pipeline_models, to_vit_tensor, extract_vit_attention_map,
    run_complete_inference_pipeline
)
from segmentation.v6.ukan_v6 import build_ukan_v6
from classification.v6.model_v6 import MultiScaleViTV6
from classification.v6.topk_proposals_v6 import TopKProposalGeneratorV6
from classification.v6.roi_generator_v6 import MultiScaleROIGeneratorV6
from explainability.attention import compute_attention_rollout


class TestPipelineAndModels(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        cls.bundle, cls.load_err = load_v6_pipeline_models(cls.device)

    def test_01_checkpoint_integrity_and_hashes(self):
        """Verify existence and cryptographic MD5 integrity of V6 checkpoints."""
        self.assertIsNone(self.load_err, f"Model bundle loading failed: {self.load_err}")
        self.assertIsNotNone(self.bundle)

        is_u_ok, actual_u_hash = verify_file_md5(UKAN_V6_PATH, EXPECTED_MD5['ukan_v6'])
        self.assertTrue(is_u_ok, f"U-KAN MD5 mismatch: {actual_u_hash} != {EXPECTED_MD5['ukan_v6']}")

        is_v_ok, actual_v_hash = verify_file_md5(VIT_V6_PATH, EXPECTED_MD5['vit_v6'])
        self.assertTrue(is_v_ok, f"ViT MD5 mismatch: {actual_v_hash} != {EXPECTED_MD5['vit_v6']}")

    def test_02_ukan_segmentation_forward_pass(self):
        """Verify U-KAN forward pass with 768x768 input produces valid probability map."""
        dummy_in = torch.randn(1, 1, 768, 768, device=self.device)
        with torch.inference_mode():
            logits = self.bundle.ukan(dummy_in)
            probs = torch.sigmoid(logits)

        self.assertEqual(logits.shape, (1, 1, 768, 768))
        self.assertFalse(torch.isnan(logits).any())
        self.assertFalse(torch.isinf(logits).any())
        self.assertTrue((probs >= 0.0).all() and (probs <= 1.0).all())

    def test_03_proposal_generation_and_fallback(self):
        """Verify Top-K candidate proposals and deterministic fallback on low-probability maps."""
        img_512 = np.random.uniform(0.1, 0.9, (512, 512)).astype(np.float32)

        # Case A: Strong lesion peak
        prob_peak = np.zeros((512, 512), dtype=np.float32)
        prob_peak[200:260, 200:260] = 0.95
        props, num_cc, fallback = self.bundle.proposal_gen.generate_proposals(img_512, prob_peak, k=3)
        self.assertEqual(len(props), 3)
        self.assertGreater(props[0]['score'], 0.5)

        # Case B: Completely empty/flat probability map
        prob_flat = np.zeros((512, 512), dtype=np.float32)
        props_fb, num_cc_fb, fallback_flag = self.bundle.proposal_gen.generate_proposals(img_512, prob_flat, k=3)
        self.assertEqual(len(props_fb), 3)
        self.assertTrue(fallback_flag)
        for p in props_fb:
            self.assertIn('bbox', p)
            self.assertIn('score', p)
            self.assertIn('center', p)

    def test_04_roi_generator_multiscale(self):
        """Verify 4 concentric scales (local, medium, large, context) and calcification patch extraction."""
        img_512 = np.random.uniform(0.1, 0.9, (512, 512)).astype(np.float32)
        proposal = {'bbox': [150, 150, 200, 200], 'score': 0.85, 'center': (175, 175)}

        crops, bboxes = self.bundle.roi_gen.generate_candidate_crops(img_512, proposal)
        for scale_name in ['local', 'medium', 'large', 'context']:
            self.assertIn(scale_name, crops)
            self.assertEqual(crops[scale_name].shape, (224, 224))
            self.assertFalse(np.isnan(crops[scale_name]).any())

        calc_patch, _ = self.bundle.roi_gen.enhance_calcification_patch(crops['local'].astype(np.float32))
        self.assertEqual(calc_patch.shape, (224, 224))
        self.assertFalse(np.isnan(calc_patch).any())

    def test_05_vit_classification_forward_pass(self):
        """Verify MultiScaleViTV6 Arm C classification forward pass and softmax probabilities."""
        k = 3
        cand_crops = {
            s: torch.randn(1, k, 3, 224, 224, device=self.device)
            for s in ('local', 'medium', 'large', 'context')
        }
        full_img = torch.randn(1, 3, 224, 224, device=self.device)
        calc_patch = torch.randn(1, 3, 224, 224, device=self.device)

        with torch.inference_mode():
            logits = self.bundle.vit(cand_crops, full_image_tensor=full_img, calc_patch_tensor=calc_patch)
            probs = torch.softmax(logits, dim=-1).squeeze(0).cpu().numpy()

        self.assertEqual(logits.shape, (1, 2))
        self.assertFalse(np.isnan(probs).any())
        self.assertFalse(np.isinf(probs).any())
        self.assertAlmostEqual(float(np.sum(probs)), 1.0, places=4)
        self.assertTrue(0.0 <= probs[0] <= 1.0)
        self.assertTrue(0.0 <= probs[1] <= 1.0)

    def test_06_batch_consistency(self):
        """Verify batch inference gives numerically identical results to sequential single inference."""
        k = 3
        c1 = {s: torch.randn(1, k, 3, 224, 224, device=self.device) for s in ('local', 'medium', 'large', 'context')}
        c2 = {s: torch.randn(1, k, 3, 224, 224, device=self.device) for s in ('local', 'medium', 'large', 'context')}
        f1, f2 = torch.randn(1, 3, 224, 224, device=self.device), torch.randn(1, 3, 224, 224, device=self.device)
        cp1, cp2 = torch.randn(1, 3, 224, 224, device=self.device), torch.randn(1, 3, 224, 224, device=self.device)

        batch_crops = {s: torch.cat([c1[s], c2[s]], dim=0) for s in ('local', 'medium', 'large', 'context')}
        batch_f = torch.cat([f1, f2], dim=0)
        batch_cp = torch.cat([cp1, cp2], dim=0)

        with torch.inference_mode():
            logits_batch = self.bundle.vit(batch_crops, full_image_tensor=batch_f, calc_patch_tensor=batch_cp)
            logits_1 = self.bundle.vit(c1, full_image_tensor=f1, calc_patch_tensor=cp1)
            logits_2 = self.bundle.vit(c2, full_image_tensor=f2, calc_patch_tensor=cp2)

        np.testing.assert_allclose(logits_batch[0].cpu().numpy(), logits_1[0].cpu().numpy(), rtol=1e-4, atol=1e-4)
        np.testing.assert_allclose(logits_batch[1].cpu().numpy(), logits_2[0].cpu().numpy(), rtol=1e-4, atol=1e-4)

    def test_07_preprocessing_robustness_and_edge_cases(self):
        """Test preprocessing with constant black, constant white, and extreme gradient images."""
        # 1. Constant zero (all black)
        img_black = np.zeros((256, 256), dtype=np.float32)
        prep_b = preprocess_mammogram_full(img_black)
        self.assertFalse(np.isnan(prep_b["enhanced"]).any())
        self.assertEqual(prep_b["input_768"].shape, (768, 768))

        # 2. Constant one (all white)
        img_white = np.ones((256, 256), dtype=np.float32)
        prep_w = preprocess_mammogram_full(img_white)
        self.assertFalse(np.isnan(prep_w["enhanced"]).any())
        self.assertEqual(prep_w["input_768"].shape, (768, 768))

        # 3. High speckle noise
        np.random.seed(123)
        noisy = np.clip(np.random.normal(0.5, 0.25, (400, 300)), 0.0, 1.0).astype(np.float32)
        prep_n = preprocess_mammogram_full(noisy)
        self.assertFalse(np.isnan(prep_n["enhanced"]).any())

    def test_08_end_to_end_inference_pipeline_latency(self):
        """Test full end-to-end pipeline execution and measure single-image inference latency."""
        mock_scan = np.random.uniform(0.1, 0.8, (512, 512)).astype(np.float32)
        t0 = time.time()
        res = run_complete_inference_pipeline(mock_scan, self.bundle)
        elapsed = time.time() - t0

        self.assertIn("classification", res)
        self.assertIn(res["classification"]["predicted_class"], ["BENIGN", "MALIGNANT"])
        self.assertGreater(elapsed, 0.0)
        print(f"\n   [End-to-End Latency on {self.device}]: {elapsed:.3f} seconds (Preprocessing + U-KAN + ViT + Attention Rollout)")


if __name__ == "__main__":
    unittest.main()

