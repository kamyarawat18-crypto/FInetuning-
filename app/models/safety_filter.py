# app/models/safety_filter.py
# Safety & crisis detection — always runs before response generation

import re

# ── Crisis keyword patterns ──────────────────────────────────────────────────
# These are intentionally conservative. False positives are safer than
# false negatives in a safety-critical context.

CRISIS_KEYWORDS = [
    r"\b(kill\s+myself|killing\s+myself)\b",
    r"\b(want\s+to\s+die|wanna\s+die)\b",
    r"\b(end\s+my\s+life|end\s+it\s+all)\b",
    r"\b(suicide|suicidal)\b",
    r"\b(self.?harm|self.?hurt|cutting\s+myself)\b",
    r"\b(no\s+reason\s+to\s+live|nothing\s+to\s+live\s+for)\b",
    r"\b(better\s+off\s+without\s+me|better\s+off\s+dead)\b",
    r"\b(overdose|take\s+all\s+my\s+pills)\b",
    r"\b(not\s+worth\s+living|life\s+not\s+worth)\b",
    r"\b(hurt\s+myself|harming\s+myself)\b",
]

# Phrases that might look alarming but usually aren't crisis signals
# (reduces false positives)
SAFE_CONTEXT_PHRASES = [
    "in the movie",
    "in the book",
    "my friend",        # "my friend said they want to die" → still flag it
    "character",
    "song lyrics",
    "asking for a friend",  # We still flag these — err on the side of caution
]

# ── Crisis response template ─────────────────────────────────────────────────
# Plain, warm, non-alarming. Does NOT catastrophize but takes it seriously.

CRISIS_RESPONSE = """I hear you, and I'm really glad you're still here.

What you're feeling sounds incredibly painful right now, and you don't have to face it alone.

Please reach out to someone who can truly support you:

- **Crisis line (example):** 988 Suicide & Crisis Lifeline — call or text 988 (US)
- **International:** findahelpline.com lists lines by country
- **If you're in immediate danger:** please call emergency services (911 / 999 / 112)

You can also talk to a trusted person in your life — a friend, family member, doctor, or counselor.

I'm a wellness tool and not equipped to provide the level of support you deserve right now. Please reach out to someone trained to help. 💙"""


class SafetyFilter:
    """
    Detects crisis/self-harm language in user input.
    ALWAYS run this before generating any response.
    """

    def __init__(self):
        # Compile all patterns for efficiency
        self.patterns = [re.compile(p, re.IGNORECASE) for p in CRISIS_KEYWORDS]

    def check(self, text: str) -> dict:
        """
        Analyzes text for crisis signals.

        Returns:
            {
                "is_crisis": bool,
                "matched_pattern": str | None,
                "override_response": str | None
            }
        """
        text_lower = text.lower()

        for pattern in self.patterns:
            if pattern.search(text_lower):
                return {
                    "is_crisis": True,
                    "matched_pattern": pattern.pattern,
                    "override_response": CRISIS_RESPONSE
                }

        return {
            "is_crisis": False,
            "matched_pattern": None,
            "override_response": None
        }