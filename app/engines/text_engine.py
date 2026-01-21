import re
import os
import numpy as np
from typing import List, Dict, Tuple
from app.config import settings
from app.core.logging import logger

try:
    import onnxruntime as ort
except ImportError:
    ort = None
    logger.warning("onnxruntime not found. ML features disabled.")

try:
    from tokenizers import Tokenizer
except ImportError:
    Tokenizer = None

class TextEngine:
    def __init__(self):
        self.tokenizer = None
        self.ort_session = None
        self.scam_patterns = [
            r"(?i)(cash\s*app|venmo|paypal|send\s*money|pay\s*for|crypto|bitcoin)",
            r"(?i)(whatsapp|telegram).*\d+",
        ]
        
    def load_models(self):
        """
        Load ONNX model and tokenizer.
        """
        try:
            model_path = os.path.join(settings.MODEL_PATH, "text_model.onnx")
            tokenizer_path = os.path.join(settings.MODEL_PATH, "text_tokenizer.json")
            
            if os.path.exists(model_path) and ort:
                logger.info(f"Loading Text Model from {model_path}...")
                self.ort_session = ort.InferenceSession(model_path)
                
                if os.path.exists(tokenizer_path) and Tokenizer:
                    logger.info(f"Loading Tokenizer from {tokenizer_path}...")
                    self.tokenizer = Tokenizer.from_file(tokenizer_path)
            else:
                logger.warning(f"Text Model or onnxruntime not available. Rules-only mode.")
        except Exception as e:
            logger.error(f"Failed to load Text Model: {e}")

    def check_rules(self, text: str) -> List[str]:
        """
        Return list of rule violations.
        """
        violations = []
        for pattern in self.scam_patterns:
            if re.search(pattern, text):
                violations.append("scam_keyword_match")
                break
        return violations

    def predict_toxicity(self, text: str) -> float:
        """
        Run inference. Returns 0.0-1.0 toxicity score.
        """
        if not self.ort_session or not self.tokenizer:
            return 0.0
            
        try:
            # 1. Tokenize
            encoded = self.tokenizer.encode(text)
            input_ids = np.expand_dims(np.array(encoded.ids, dtype=np.int64), axis=0)
            # Some models also need attention_mask
            attention_mask = np.expand_dims(np.array(encoded.attention_mask, dtype=np.int64), axis=0)
            
            # 2. Run
            # Roberta usually takes input_ids and attention_mask
            inputs = {
                "input_ids": input_ids,
                "attention_mask": attention_mask
            }
            outputs = self.ort_session.run(None, inputs)
            
            # 3. Post-process (Softmax on logits)
            logits = outputs[0][0]
            # Unbiased toxic roberta usually has several classes
            # Index 0: not_toxic, Index 1: toxic
            # Apply softmax
            exp_logits = np.exp(logits - np.max(logits))
            probs = exp_logits / np.sum(exp_logits)
            
            toxic_prob = float(probs[1])
            logger.info(f"Text Toxicity Prob: {toxic_prob}")
            return toxic_prob
            
        except Exception as e:
            logger.error(f"Text inference failed: {e}")
            return 0.0
