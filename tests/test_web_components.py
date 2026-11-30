import os
import io
import unittest
import numpy as np
from PIL import Image

from app.preprocessing import load_image_from_upload
from app.visualization import (
    create_segmentation_overlay,
    create_attention_overlay,
    render_confusion_matrix_plot
)
from app.components import (
    render_prediction_card,
    render_safety_disclaimer
)

class MockUploadedFile:
    def __init__(self, name: str, data: bytes):
        self.name = name
        self._data = data
        self._io = io.BytesIO(data)

    def read(self, *args):
        return self._io.read(*args)

    def seek(self, pos: int):
        self._io.seek(pos)


class TestWebComponentsAndUploads(unittest.TestCase):

    def test_01_valid_png_upload(self):
        """Verify uploading a valid PNG file produces standardized 2D float32 [0.0, 1.0] image."""
        img = Image.new("L", (128, 128), color=128)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        uploaded = MockUploadedFile("scan_test.png", buf.getvalue())

        parsed = load_image_from_upload(uploaded)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed.ndim, 2)
        self.assertEqual(parsed.shape, (128, 128))
        self.assertTrue(0.0 <= parsed.min() and parsed.max() <= 1.0)

    def test_02_corrupted_image_upload_error_handling(self):
        """Verify uploading corrupted bytes raises ValueError with clear error message."""
        corrupted_bytes = b"NOT_A_VALID_IMAGE_HEADER_123456789"
        uploaded = MockUploadedFile("corrupted.png", corrupted_bytes)

        with self.assertRaises(ValueError) as ctx:
            load_image_from_upload(uploaded)
        self.assertIn("Unsupported or corrupted", str(ctx.exception))

    def test_03_tiny_image_upload_error_handling(self):
        """Verify uploading an image smaller than 32x32 is rejected."""
        img_tiny = Image.new("L", (16, 16), color=100)
        buf = io.BytesIO()
        img_tiny.save(buf, format="PNG")
        uploaded = MockUploadedFile("tiny.png", buf.getvalue())

        with self.assertRaises(ValueError) as ctx:
            load_image_from_upload(uploaded)
        self.assertTrue("small" in str(ctx.exception) or "corrupted" in str(ctx.exception))

    def test_04_visualization_overlays(self):
        """Verify segmentation and attention overlay image generators return valid 3-channel RGB arrays."""
        img_512 = np.random.uniform(0, 1, (512, 512)).astype(np.float32)
        prob_map = np.zeros((512, 512), dtype=np.float32)
        prob_map[100:150, 100:150] = 0.9
        proposals = [{'bbox': [100, 100, 150, 150], 'score': 0.9, 'center': (125, 125)}]

        seg_overlay = create_segmentation_overlay(img_512, prob_map, proposals)
        self.assertEqual(seg_overlay.shape, (512, 512, 3))
        self.assertEqual(seg_overlay.dtype, np.uint8)

        crop_224 = np.random.uniform(0, 1, (224, 224)).astype(np.float32)
        attn_map = np.random.uniform(0, 1, (224, 224)).astype(np.float32)
        attn_overlay = create_attention_overlay(crop_224, attn_map)
        self.assertEqual(attn_overlay.shape, (224, 224, 3))
        self.assertEqual(attn_overlay.dtype, np.uint8)

    def test_05_confusion_matrix_rendering(self):
        """Verify confusion matrix plot generates a valid matplotlib Figure."""
        cm_dict = {"tn": 195, "fp": 116, "fn": 71, "tp": 144}
        fig = render_confusion_matrix_plot(cm_dict)
        self.assertIsNotNone(fig)


if __name__ == "__main__":
    unittest.main()

