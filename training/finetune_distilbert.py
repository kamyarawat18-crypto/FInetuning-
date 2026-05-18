# training/finetune_distilbert.py
# Fine-tune DistilBERT for emotion classification
# Run this once to create app/models/distilbert_emotion/

import json
import torch
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from transformers import (
    DistilBertTokenizer,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments
)
from torch.utils.data import Dataset

# ── Config ───────────────────────────────────────────────────────────────────
DATASET_PATH = "data/dataset.jsonl"
OUTPUT_DIR = "app/models/distilbert_emotion"
MODEL_NAME = "distilbert-base-uncased"
NUM_EPOCHS = 5
BATCH_SIZE = 8  # Keep small for CPU training

LABEL2ID = {"anxious": 0, "sad": 1, "angry": 2, "overwhelmed": 3, "neutral": 4}
ID2LABEL = {v: k for k, v in LABEL2ID.items()}


# ── Dataset class ─────────────────────────────────────────────────────────────

class EmotionDataset(Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item


# ── Data loading ──────────────────────────────────────────────────────────────

def load_data():
    texts, labels = [], []
    with open(DATASET_PATH) as f:
        for line in f:
            item = json.loads(line)
            texts.append(item["input"])
            labels.append(LABEL2ID[item["emotion"]])
    return texts, labels


# ── Training ──────────────────────────────────────────────────────────────────

def train():
    print("Loading data...")
    texts, labels = load_data()
    print(f"Loaded {len(texts)} examples.")

    # Train/val split
    X_train, X_val, y_train, y_val = train_test_split(
        texts, labels, test_size=0.15, random_state=42, stratify=labels
    )

    print("Tokenizing...")
    tokenizer = DistilBertTokenizer.from_pretrained(MODEL_NAME)
    train_enc = tokenizer(X_train, truncation=True, padding=True, max_length=128)
    val_enc   = tokenizer(X_val,   truncation=True, padding=True, max_length=128)

    train_dataset = EmotionDataset(train_enc, y_train)
    val_dataset   = EmotionDataset(val_enc,   y_val)

    print("Loading model...")
    model = DistilBertForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=len(LABEL2ID),
        id2label=ID2LABEL,
        label2id=LABEL2ID
    )

    # Training config
    # Note: for 50-100 examples, overfitting is expected — this is a demo.
    # In production, use a larger dataset (GoEmotions, EmoInt, etc.)
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=NUM_EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        logging_steps=10,
        report_to="none",  # Disable wandb etc.
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
    )

    print("Training...")
    trainer.train()

    print("Saving model...")
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    trainer.save_model(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)

    # Evaluation
    predictions = trainer.predict(val_dataset)
    preds = np.argmax(predictions.predictions, axis=1)
    print("\nClassification Report:")
    print(classification_report(y_val, preds, target_names=list(LABEL2ID.keys())))
    print(f"\nModel saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    train()