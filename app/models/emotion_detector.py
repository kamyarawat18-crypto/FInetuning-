# app/models/emotion_detector.py
# Emotion detection: TF-IDF baseline + DistilBERT transformer

import json
import numpy as np
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
import pickle


# ── Baseline: TF-IDF + Logistic Regression ──────────────────────────────────

class BaselineEmotionDetector:
    """
    Fast, lightweight detector using TF-IDF features + logistic regression.
    """

    EMOTIONS = ["anxious", "sad", "angry", "overwhelmed", "neutral"]

    def __init__(self):
        self.pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=5000,
                sublinear_tf=True
            )),
            ("clf", LogisticRegression(
                max_iter=1000,
                C=1.0,
                solver="lbfgs"
            ))
        ])
        self.label_encoder = LabelEncoder()
        self.trained = False

    def train(self, texts: list, labels: list):
        y = self.label_encoder.fit_transform(labels)
        self.pipeline.fit(texts, y)
        self.trained = True
        print(f"[BaselineDetector] Trained on {len(texts)} examples.")

    def predict(self, text: str) -> dict:
        if not self.trained:
            raise RuntimeError("Model not trained. Call train() first.")

        probs = self.pipeline.predict_proba([text])[0]
        predicted_idx = int(np.argmax(probs))
        predicted_label = self.label_encoder.inverse_transform([predicted_idx])[0]
        confidence = float(probs[predicted_idx])

        return {
            "emotion": predicted_label,
            "confidence": round(confidence, 3),
            "model": "baseline"
        }

    def save(self, path: str = "app/models/baseline_model.pkl"):
        with open(path, "wb") as f:
            pickle.dump((self.pipeline, self.label_encoder), f)
        print(f"[BaselineDetector] Saved to {path}")

    def load(self, path: str = "app/models/baseline_model.pkl"):
        with open(path, "rb") as f:
            self.pipeline, self.label_encoder = pickle.load(f)
        self.trained = True
        print(f"[BaselineDetector] Loaded from {path}")


# ── Transformer: DistilBERT ──────────────────────────────────────────────────

class TransformerEmotionDetector:
    """
    More accurate detector using DistilBERT.
    Falls back to baseline automatically if model files not found.
    """

    LABEL_MAP = {0: "anxious", 1: "sad", 2: "angry", 3: "overwhelmed", 4: "neutral"}

    def __init__(self, model_path: str = "app/models/distilbert_emotion"):
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self._loaded = False

    def load(self):
        try:
            from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
            import torch
            self.tokenizer = DistilBertTokenizer.from_pretrained(self.model_path)
            self.model = DistilBertForSequenceClassification.from_pretrained(self.model_path)
            self.model.eval()
            self._loaded = True
            print("[TransformerDetector] Model loaded.")
        except Exception as e:
            print(f"[TransformerDetector] Could not load: {e}. Falling back to baseline.")
            self._loaded = False

    def predict(self, text: str) -> dict:
        if not self._loaded:
            raise RuntimeError("Transformer model not loaded.")

        import torch
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=128)
        with torch.no_grad():
            logits = self.model(**inputs).logits
        probs = torch.softmax(logits, dim=-1)[0].numpy()
        idx = int(np.argmax(probs))

        return {
            "emotion": self.LABEL_MAP[idx],
            "confidence": round(float(probs[idx]), 3),
            "model": "transformer"
        }


# ── Unified interface ────────────────────────────────────────────────────────

class EmotionDetector:
    """
    Unified detector — tries transformer first, falls back to baseline.
    This is the class imported everywhere else.
    """

    def __init__(self):
        self.baseline = BaselineEmotionDetector()
        self.transformer = TransformerEmotionDetector()

        baseline_path = Path("app/models/baseline_model.pkl")
        if baseline_path.exists():
            self.baseline.load()
        else:
            self._train_baseline_from_dataset()

        self.transformer.load()

    def _train_baseline_from_dataset(self):
        dataset_path = Path("data/dataset.jsonl")
        if not dataset_path.exists():
            raise FileNotFoundError("data/dataset.jsonl not found.")

        texts, labels = [], []
        with open(dataset_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    item = json.loads(line)
                    texts.append(item["input"])
                    labels.append(item["emotion"])

        self.baseline.train(texts, labels)
        self.baseline.save()

    def predict(self, text: str) -> dict:
        if self.transformer._loaded:
            result = self.transformer.predict(text)
            if result["confidence"] < 0.55:
                baseline_result = self.baseline.predict(text)
                if baseline_result["confidence"] > result["confidence"]:
                    return baseline_result
            return result

        return self.baseline.predict(text)