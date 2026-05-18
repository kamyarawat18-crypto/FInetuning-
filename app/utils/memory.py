# app/utils/memory.py
# Lightweight memory: stores last 5 interactions + emotion history

import json
import os
from datetime import datetime
from collections import Counter

MEMORY_FILE = "data/memory.json"
MAX_HISTORY = 5


class MemoryModule:
    """
    Stores recent interactions and emotion history.
    Provides simple pattern insights.
    Uses JSON for persistence — simple and portable.
    """

    def __init__(self):
        self.history = []  # List of recent interaction dicts
        self._load()

    def _load(self):
        """Load memory from disk if it exists."""
        if os.path.exists(MEMORY_FILE):
            try:
                with open(MEMORY_FILE) as f:
                    data = json.load(f)
                self.history = data.get("history", [])
            except json.JSONDecodeError:
                self.history = []

    def _save(self):
        """Persist current memory to disk."""
        os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
        with open(MEMORY_FILE, "w") as f:
            json.dump({"history": self.history}, f, indent=2)

    def add(self, user_text: str, emotion: str, response: str):
        """Add a new interaction to memory, keeping only the last MAX_HISTORY."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "input": user_text,
            "emotion": emotion,
            "response": response[:200]  # Truncate for storage efficiency
        }
        self.history.append(entry)
        # Keep only the most recent MAX_HISTORY entries
        self.history = self.history[-MAX_HISTORY:]
        self._save()

    def get_recent(self, n: int = 3) -> list:
        """Return the n most recent interactions."""
        return self.history[-n:]

    def get_emotion_counts(self) -> dict:
        """Count emotion frequency across stored history."""
        emotions = [entry["emotion"] for entry in self.history]
        return dict(Counter(emotions))

    def get_insight(self) -> str | None:
        """
        Generate a simple pattern insight if a pattern exists.
        Returns None if there's not enough data.
        """
        if len(self.history) < 3:
            return None

        counts = self.get_emotion_counts()
        if not counts:
            return None

        most_common_emotion, count = max(counts.items(), key=lambda x: x[1])
        total = sum(counts.values())

        # Only surface an insight if the pattern is meaningful
        if count / total >= 0.5 and count >= 2:
            messages = {
                "anxious":     "You've been feeling anxious quite often lately. That takes a toll — be kind to yourself.",
                "sad":         "Sadness has been showing up a lot for you recently. You don't have to carry that alone.",
                "angry":       "You've been dealing with a lot of frustration lately. That matters and is worth addressing.",
                "overwhelmed": "Overwhelm has been a recurring theme. It might be time to look at what can be simplified.",
                "neutral":     "Things have been fairly stable lately — that's worth acknowledging.",
            }
            return messages.get(most_common_emotion)

        return None

    def clear(self):
        """Wipe all stored memory."""
        self.history = []
        self._save()