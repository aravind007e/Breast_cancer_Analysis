"""
Classification module for Vision Transformer (ViT) based benign vs malignant diagnosis.
"""

from .vit_model import VisionTransformerClassifier, build_vit_from_config
from .dataset import MammographyROIDataset, get_classification_loaders
from .inference import classify_roi, predict_lesion

__all__ = [
    "VisionTransformerClassifier",
    "build_vit_from_config",
    "MammographyROIDataset",
    "get_classification_loaders",
    "classify_roi",
    "predict_lesion"
]
