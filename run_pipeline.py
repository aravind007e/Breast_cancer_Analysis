import os
import sys
import argparse
import logging
import json
from typing import Dict, Any, Optional, Union
import numpy as np
import yaml
import torch
from PIL import Image
import cv2

from utils.seed import set_seed, get_device
from utils.visualization import plot_preprocessing_comparison, plot_segmentation_prediction, plot_attention_overlay
from preprocessing.enhancement import enhance_mammogram
from preprocessing.normalization import normalize_intensity
from segmentation.ukan import UKAN, build_ukan_from_config
from segmentation.inference import segment_and_crop
from classification.vit_model import VisionTransformerClassifier, build_vit_from_config
from classification.inference import classify_roi
from explainability.attention import extract_vit_attention
from explainability.visualization import overlay_attention_map, EXPLAINABILITY_DISCLAIMER

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(levelname)s] %(message)s")
logger = logging.getLogger("DiagnosticPipeline")


class BreastCancerPipeline:
    """
    Unified End-to-End Deep Learning Pipeline for Mammogram Analysis:
    Input Mammogram -> Wiener Filtering -> CLAHE -> U-KAN Segmentation -> ROI Extraction -> ViT -> Explainability
    """
    def __init__(
        self,
        config_path: str = "config.yaml",
        ukan_checkpoint: Optional[str] = None,
        vit_checkpoint: Optional[str] = None
    ):
        self.config_path = config_path
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = {}

        self.seed = self.config.get("project", {}).get("seed", 42)
        set_seed(self.seed)
        self.device = get_device(self.config.get("project", {}).get("device", "auto"))

        # Model Checkpoint Paths
        self.ukan_ckpt = ukan_checkpoint or self.config.get("segmentation", {}).get("checkpoint_path", "models/ukan_best.pth")
        self.vit_ckpt = vit_checkpoint or self.config.get("classification", {}).get("checkpoint_path", "models/vit_best.pth")

        self.ukan_model = None
        self.vit_model = None

        self._load_models()

    def _load_models(self):
        """Loads available model weights or maintains clean uninstantiated status without fabricating."""
        # 1. U-KAN Model
        if os.path.exists(self.ukan_ckpt):
            try:
                self.ukan_model = build_ukan_from_config(self.config).to(self.device)
                ckpt = torch.load(self.ukan_ckpt, map_location=self.device)
                sd = ckpt["model_state_dict"] if "model_state_dict" in ckpt else ckpt
                self.ukan_model.load_state_dict(sd)
                self.ukan_model.eval()
                logger.info(f"Loaded trained U-KAN checkpoint: {self.ukan_ckpt}")
            except Exception as e:
                logger.warning(f"Failed to load U-KAN checkpoint ({e}). Running segmentation in untrain mode.")
                self.ukan_model = None
        else:
            logger.info(f"U-KAN checkpoint '{self.ukan_ckpt}' not found. Training required for full inference.")

        # 2. ViT Model
        if os.path.exists(self.vit_ckpt):
            try:
                self.vit_model = build_vit_from_config(self.config).to(self.device)
                ckpt = torch.load(self.vit_ckpt, map_location=self.device)
                sd = ckpt["model_state_dict"] if "model_state_dict" in ckpt else ckpt
                self.vit_model.load_state_dict(sd)
                self.vit_model.eval()
                logger.info(f"Loaded trained ViT checkpoint: {self.vit_ckpt}")
            except Exception as e:
                logger.warning(f"Failed to load ViT checkpoint ({e}). Running classification in untrain mode.")
                self.vit_model = None
        else:
            logger.info(f"ViT checkpoint '{self.vit_ckpt}' not found. Training required for full inference.")

    def run(self, image_input: Union[str, np.ndarray, Image.Image]) -> Dict[str, Any]:
        """
        Executes the full pipeline on a single input mammogram.

        Args:
            image_input: File path string, 2D/3D numpy array, or PIL Image.

        Returns:
            Dictionary with intermediate images, masks, ROI, classification, and attention maps.
        """
        # 1. Load image to numpy array
        if isinstance(image_input, str):
            if not os.path.exists(image_input):
                raise FileNotFoundError(f"Mammogram image not found at: {image_input}")
            img_arr = np.array(Image.open(image_input).convert("L"), dtype=np.float32)
        elif isinstance(image_input, Image.Image):
            img_arr = np.array(image_input.convert("L"), dtype=np.float32)
        elif isinstance(image_input, np.ndarray):
            img_arr = image_input.copy()
        else:
            raise ValueError(f"Unsupported image input type: {type(image_input)}")

        # 2. Preprocessing & Wiener Filtering
        prep_results = enhance_mammogram(img_arr, config=self.config.get("preprocessing", {}))
        orig_img = prep_results["original"]
        wiener_img = prep_results["wiener"]
        enhanced_img = prep_results["enhanced"]

        # 3. U-KAN Segmentation & ROI Extraction
        roi_cfg = self.config.get("roi_extraction", {})
        seg_results = segment_and_crop(
            model=self.ukan_model,
            preprocessed_image=enhanced_img,
            device=self.device,
            threshold=roi_cfg.get("mask_threshold", 0.5),
            min_area_pixels=roi_cfg.get("min_lesion_area_pixels", 50),
            margin_ratio=roi_cfg.get("margin_ratio", 0.20),
            target_roi_size=tuple(roi_cfg.get("target_roi_size", [224, 224]))
        )

        roi_img = seg_results["roi"]
        prob_mask = seg_results.get("probability_mask", np.zeros_like(enhanced_img))
        binary_mask = seg_results["binary_mask"]
        roi_detected = seg_results["roi_detected"]
        bbox = seg_results["bounding_box"]

        # 4. ViT Classification
        if self.vit_model is not None:
            cls_result = classify_roi(roi_img, model=self.vit_model, device=self.device)
        else:
            cls_result = {
                "status": "model_missing",
                "predicted_class": "Model Checkpoint Not Available",
                "class_id": -1,
                "confidence": 0.0,
                "probabilities": {"Benign": 0.0, "Malignant": 0.0}
            }

        # 5. Explainability & Attention Rollout
        exp_cfg = self.config.get("explainability", {})
        if self.vit_model is not None:
            attention_map = extract_vit_attention(
                model=self.vit_model,
                roi_image=roi_img,
                device=self.device,
                discard_ratio=exp_cfg.get("discard_ratio", 0.9)
            )
            overlay_roi = overlay_attention_map(
                base_image=roi_img,
                attention_map=attention_map,
                alpha=exp_cfg.get("overlay_alpha", 0.55),
                colormap=exp_cfg.get("colormap", "jet")
            )
        else:
            attention_map = np.zeros_like(roi_img)
            overlay_roi = np.stack([roi_img, roi_img, roi_img], axis=-1)

        return {
            "status": "success",
            "original_image": orig_img,
            "filtered_image": wiener_img,
            "enhanced_image": enhanced_img,
            "segmentation_mask": prob_mask,
            "binary_mask": binary_mask,
            "roi_detected": roi_detected,
            "bounding_box": bbox,
            "roi": roi_img,
            "predicted_class": cls_result["predicted_class"],
            "class_id": cls_result["class_id"],
            "confidence": cls_result["confidence"],
            "probabilities": cls_result["probabilities"],
            "attention_map": attention_map,
            "overlay_roi": overlay_roi,
            "disclaimer": EXPLAINABILITY_DISCLAIMER
        }


def run_pipeline(
    image_path: str,
    config_path: str = "config.yaml",
    save_dir: str = "results/figures"
) -> Dict[str, Any]:
    """Top-level pipeline function."""
    pipeline = BreastCancerPipeline(config_path=config_path)
    results = pipeline.run(image_path)

    os.makedirs(save_dir, exist_ok=True)
    
    # Save visual outputs
    plot_preprocessing_comparison(
        results["original_image"],
        results["filtered_image"],
        results["enhanced_image"],
        save_path=os.path.join(save_dir, "pipeline_preprocessing.png")
    )
    
    plot_segmentation_prediction(
        results["enhanced_image"],
        results["binary_mask"],
        bbox=results["bounding_box"],
        save_path=os.path.join(save_dir, "pipeline_segmentation.png")
    )
    
    plot_attention_overlay(
        results["roi"],
        results["attention_map"],
        save_path=os.path.join(save_dir, "pipeline_attention.png")
    )

    return results


def run_smoke_test(config_path: str = "config.yaml") -> bool:
    """
    Lightweight, end-to-end smoke test validating the entire architecture without requiring prior model training.
    """
    print("\n" + "=" * 65)
    print("STARTING END-TO-END SYSTEM SMOKE TEST")
    print("=" * 65)

    try:
        # 1. Config & Seeding
        print("[1/6] Loading Configuration & Seeding...")
        with open(config_path, "r") as f:
            cfg = yaml.safe_load(f)
        set_seed(42)
        device = get_device("auto")
        print(f"      OK. Seed: 42 | Device: {device}")

        # 2. Synthetic Mammogram Generation
        print("[2/6] Generating Synthetic Mammogram Phantom with Simulated Speckle Noise...")
        np.random.seed(42)
        y, x = np.mgrid[:512, :512]
        breast_mask = ((x - 240)**2 + (y - 256)**2) < 220**2
        phantom = np.zeros((512, 512), dtype=np.float32)
        phantom[breast_mask] = 0.5 + 0.15 * np.sin(x[breast_mask] / 25.0)
        lesion_mask = ((x - 300)**2 + (y - 240)**2) < 30**2
        phantom[lesion_mask] += 0.35
        noise = np.random.normal(0, 0.05, (512, 512))
        synthetic_img = np.clip(phantom + noise * breast_mask, 0.0, 1.0)
        print(f"      OK. Phantom generated ({synthetic_img.shape}, min={synthetic_img.min():.2f}, max={synthetic_img.max():.2f})")

        # 3. Preprocessing (Wiener + CLAHE)
        print("[3/6] Running Wiener Filtering & CLAHE Enhancement...")
        prep = enhance_mammogram(synthetic_img, config=cfg.get("preprocessing", {}))
        assert "wiener" in prep and "enhanced" in prep
        print("      OK. Wiener filtering & CLAHE succeeded.")

        # 4. U-KAN Architecture Test
        print("[4/6] Instantiating U-KAN Model & Testing Forward Pass...")
        ukan = UKAN(in_channels=1, out_channels=1, init_features=16).to(device)
        tensor_in = torch.from_numpy(prep["enhanced"]).unsqueeze(0).unsqueeze(0).float().to(device)
        with torch.no_grad():
            ukan_logits = ukan(tensor_in)
        assert ukan_logits.shape == (1, 1, 512, 512)
        print(f"      OK. U-KAN output shape: {ukan_logits.shape}")

        # 5. ROI Extraction
        print("[5/6] Testing ROI Extraction with Fallback Strategy...")
        sim_mask = ((x - 300)**2 + (y - 240)**2 < 30**2).astype(np.float32)
        roi_res = segment_and_crop(
            model=ukan,
            preprocessed_image=prep["enhanced"],
            device=device
        )
        assert "roi" in roi_res and roi_res["roi"].shape == (224, 224)
        print(f"      OK. Extracted ROI shape: {roi_res['roi'].shape} (Detected: {roi_res['roi_detected']})")

        # 6. ViT & Explainability Rollout Test
        print("[6/6] Testing ViT Forward Pass & Attention Rollout...")
        vit = VisionTransformerClassifier(model_name="vit_base_patch16_224", pretrained=False).to(device)
        cls_res = classify_roi(roi_res["roi"], model=vit, device=device)
        attn_map = extract_vit_attention(vit, roi_res["roi"], device=device)
        overlay = overlay_attention_map(roi_res["roi"], attn_map)
        assert attn_map.shape == (224, 224)
        assert overlay.shape == (224, 224, 3)
        print(f"      OK. ViT prediction: {cls_res['predicted_class']} (Confidence: {cls_res['confidence']:.2f}%)")
        print(f"      OK. Attention map & overlay shape: {overlay.shape}")

        print("=" * 65)
        print("SMOKE TEST COMPLETED SUCCESSFULLY: ALL MODULES FUNCTIONAL!")
        print("=" * 65 + "\n")
        return True
    except Exception as e:
        print(f"\n[!] SMOKE TEST FAILED with error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run complete breast cancer diagnostic pipeline or smoke test.")
    parser.add_argument("--image", type=str, default=None, help="Path to mammogram image")
    parser.add_argument("--config", type=str, default="config.yaml", help="Path to config.yaml")
    parser.add_argument("--smoke-test", action="store_true", help="Execute lightweight system smoke test")
    args = parser.parse_args()

    if args.smoke_test:
        success = run_smoke_test(config_path=args.config)
        sys.exit(0 if success else 1)
    elif args.image:
        results = run_pipeline(image_path=args.image, config_path=args.config)
        print("\n" + "-"*40)
        print("AI-ASSISTED ANALYSIS RESULT")
        print("-"*40)
        print(f"Classification: {results['predicted_class']}")
        print(f"Confidence:     {results['confidence']:.2f}%")
        print(f"Segmentation:   {'ROI detected' if results['roi_detected'] else 'No reliable ROI detected'}")
        if results['bounding_box']:
            print(f"Bounding Box:   {results['bounding_box']}")
        print(f"Explainability: Attention heatmap generated")
        print("-"*40)
        print("DISCLAIMER:")
        print(results['disclaimer'])
        print("-"*40 + "\n")
    else:
        parser.print_help()
