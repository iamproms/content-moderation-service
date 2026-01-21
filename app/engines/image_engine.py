import os
import numpy as np
from PIL import Image
from typing import Dict, Tuple
from app.config import settings
from app.core.logging import logger

try:
    import onnxruntime as ort
except ImportError:
    ort = None
    logger.warning("onnxruntime not found. ML features disabled.")

class ImageEngine:
    def __init__(self):
        self.ort_session = None
        
    def load_models(self):
        try:
            model_path = os.path.join(settings.MODEL_PATH, "nsfw_model.onnx")
            if os.path.exists(model_path):
                logger.info(f"Loading Image Model from {model_path}...")
                self.ort_session = ort.InferenceSession(model_path)
            else:
                logger.warning(f"Image Model not found at {model_path}. NSFW detection disabled.")
        except Exception as e:
            logger.error(f"Failed to load Image Model: {e}")

    def predict_nsfw(self, image: Image.Image) -> float:
        """
        Returns NSFW probability 0.0-1.0
        """
        if not self.ort_session:
            return 0.0
            
        try:
            # 1. Resize to 224x224
            img = image.resize((224, 224), Image.BILINEAR)
            
            # 2. Convert to Numpy (HWC)
            img_data = np.array(img).astype(np.float32)
            
            # 3. Handle Channels (RGBA -> RGB)
            if img_data.shape[-1] == 4:
                img_data = img_data[..., :3]
                
            # 4. Normalize (ViT/MobileNet standard)
            # Most modern HF models use mean=[0.5, 0.5, 0.5] and std=[0.5, 0.5, 0.5]
            # which maps 0-255 to -1 to 1.
            img_data = (img_data / 255.0 - 0.5) / 0.5
            
            # 5. Transpose to CHW (Required by ONNX)
            img_data = np.transpose(img_data, (2, 0, 1))
            
            # 6. Add Batch Dimension (BCHW)
            img_data = np.expand_dims(img_data, axis=0)
            
            # 7. Run Inference
            input_name = self.ort_session.get_inputs()[0].name
            logger.info(f"Running inference on input: {input_name}, shape: {img_data.shape}")
            outputs = self.ort_session.run(None, {input_name: img_data})
            
            # 8. Post-process
            # Output shape is usually [1, 2]
            result = outputs[0][0]
            logger.info(f"Raw Model Result: {result}")
            
            if len(result) >= 5:
                # 5-class labels: 0: drawings, 1: hentai, 2: neutral, 3: porn, 4: sexy
                exp_res = np.exp(result - np.max(result))
                probs = exp_res / np.sum(exp_res)
                
                # We sum Hentai (1), Porn (3), and Sexy (4)
                nsfw_prob = float(probs[1] + probs[3] + probs[4])
                
                logger.info(f"5-Class Probabilities: {probs.tolist()}")
                logger.info(f"Detailed: Hentai: {probs[1]:.4f}, Porn: {probs[3]:.4f}, Sexy: {probs[4]:.4f}")
                logger.info(f"Total NSFW Score: {nsfw_prob:.4f}")
                
                return nsfw_prob
                
            elif len(result) >= 2:
                # Standard 2-class: Index 1 is NSFW
                exp_res = np.exp(result - np.max(result))
                probs = exp_res / np.sum(exp_res)
                nsfw_prob = float(probs[1])
                logger.info(f"2-Class Probabilities: {probs.tolist()} | NSFW: {nsfw_prob}")
                return nsfw_prob
            elif len(result) == 1:
                # Sigmoid output
                val = float(result[0])
                if val < 0 or val > 1:
                    val = 1 / (1 + np.exp(-val))
                return val
            else:
                return 0.0
                
        except Exception as e:
            logger.error(f"Inference failed: {e}", exc_info=True)
            return 0.0

    def extract_text(self, image: Image.Image) -> str:
        """
        Extract text from image using OCR.
        Placeholder for EasyOCR/PaddleOCR integration.
        """
        # In production:
        # result = self.ocr_reader.readtext(np.array(image))
        # return " ".join([res[1] for res in result])
        return ""
