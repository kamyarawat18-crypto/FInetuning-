from app.models.emotion_detector import EmotionDetector
from app.models.safety_filter import SafetyFilter
from app.models.response_generator import ResponseGenerator
from app.utils.memory import MemoryModule


class MentalWellnessAssistant:

    def __init__(self):
        print("Initializing Mental Wellness Assistant...")
        self.safety = SafetyFilter()
        self.detector = EmotionDetector()
        self.generator = ResponseGenerator()
        self.memory = MemoryModule()
        print("Ready.")

    def analyze(self, user_text: str) -> dict:
        text = user_text.strip()
        if not text:
            return {"error": "Empty input"}

        safety_result = self.safety.check(text)
        if safety_result["is_crisis"]:
            return {
                "emotion": "crisis",
                "confidence": 1.0,
                "response": safety_result["override_response"],
                "strategies": [],
                "music": [],
                "situation_action": None,
                "is_panic": False,
                "is_happy": False,
                "insight": None,
                "is_crisis": True,
                "source": "safety_override"
            }

        detection = self.detector.predict(text)
        emotion = detection["emotion"]
        confidence = detection["confidence"]

        insight = self.memory.get_insight()
        gen_result = self.generator.generate(text, emotion, confidence)
        self.memory.add(text, gen_result["emotion"], gen_result["response"])

        return {
            "emotion": gen_result["emotion"],
            "confidence": confidence,
            "response": gen_result["response"],
            "strategies": gen_result["strategies"],
            "music": gen_result.get("music", []),
            "situation_action": gen_result.get("situation_action"),
            "is_panic": gen_result.get("is_panic", False),
            "is_happy": gen_result.get("is_happy", False),
            "insight": insight,
            "is_crisis": False,
            "source": gen_result["source"]
        }