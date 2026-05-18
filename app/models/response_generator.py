import os
from dotenv import load_dotenv

load_dotenv()

COPING_STRATEGIES = {
    "anxious": [
        "Try box breathing: inhale 4 counts, hold 4, exhale 4, hold 4. Repeat 3 times.",
        "Ground yourself: name 5 things you see, 4 you can touch, 3 you hear.",
        "Write down your worry and ask: what is the most realistic outcome?",
        "Try a brief body scan and consciously relax where you hold tension.",
        "Set a 10 minute worry window then redirect attention to something concrete.",
    ],
    "sad": [
        "Be gentle with yourself today. Sadness deserves space not suppression.",
        "Try writing down 3 small things that were okay today however minor.",
        "Reach out to one person. A text a call anything. Connection helps.",
        "Spend a few minutes in sunlight or fresh air if you can.",
        "Do something that requires just enough focus to occupy your mind.",
    ],
    "angry": [
        "Step away from the situation for 20 minutes before responding.",
        "Physical movement helps. A brisk walk jumping jacks or stretching.",
        "Write out everything you are feeling without filtering then do not send it.",
        "Splash cold water on your face or wrists to reset your nervous system.",
        "Try to identify the feeling beneath the anger. Hurt fear or unmet need.",
    ],
    "overwhelmed": [
        "Write everything down then circle only the 3 most important items.",
        "Do the 2 minute rule: if a task takes under 2 minutes do it now.",
        "Take a 10 minute break with no phone no tasks. Just exist.",
        "Break your biggest task into the smallest possible first step.",
        "Ask what can I delay delegate or drop. Even one thing creates breathing room.",
    ],
    "neutral": [
        "A check in is a healthy habit. Is there anything on your mind worth exploring?",
        "Sometimes neutral days are rest days. How do you want to feel tomorrow?",
        "Is there one thing you could do today just for enjoyment?",
    ],
    "panic": [
        "You are safe right now. This feeling will pass in a few minutes.",
        "Try box breathing right now: breathe in for 4 hold for 4 out for 4.",
        "Put your feet flat on the floor and press down. Feel the ground beneath you.",
        "Splash cold water on your face or hold ice cubes in your hands.",
        "Name 5 things you can see around you right now. Say them out loud.",
    ],
    "happy": [
        "This is worth savoring. Take a moment to actually feel this fully.",
        "Write down what made today good so you can look back on it later.",
        "Share this feeling with someone you care about.",
        "Notice what contributed to this feeling. More of that please.",
        "Celebrate properly. You deserve good moments.",
    ],
}

SITUATION_ACTIONS = {
    "panic": {
        "action": "breathing",
        "message": "Let me guide you through a breathing exercise right now.",
        "link": "Breathing Exercise"
    },
    "anxious": {
        "action": "breathing",
        "message": "A quick breathing exercise can help calm your nervous system.",
        "link": "Breathing Exercise"
    },
    "sad": {
        "action": "journal",
        "message": "Writing about it might help you process what you are feeling.",
        "link": "Journal"
    },
    "overwhelmed": {
        "action": "breathing",
        "message": "Let us slow things down with a quick breathing exercise.",
        "link": "Breathing Exercise"
    },
    "angry": {
        "action": "journal",
        "message": "Try writing out exactly what you are feeling without filtering it.",
        "link": "Journal"
    },
    "happy": {
        "action": "journal",
        "message": "Write this moment down so you can look back on it on harder days.",
        "link": "Journal"
    },
}

PANIC_KEYWORDS = [
    "panic attack", "heart racing", "heart beating fast", "cant breathe",
    "can't breathe", "chest tight", "chest pain", "hyperventilating",
    "freaking out", "losing control", "going crazy", "heart pounding",
    "shaking badly", "feel like dying", "feel like im dying",
    "feel like i'm dying", "numb hands", "tingling", "sweating badly",
    "heart beat", "heartbeat fast", "pulse racing", "don't know what to do",
    "i don't know what to do", "please help", "help me",
]

HAPPY_KEYWORDS = [
    "so happy", "really happy", "feeling great", "feeling amazing",
    "so excited", "really excited", "on top of the world", "best day",
    "fantastic", "wonderful", "so good", "feeling good", "great day",
    "loving life", "so grateful", "blessed", "thrilled", "ecstatic",
    "overjoyed", "pumped", "stoked", "feeling blessed", "feeling positive",
    "amazing day", "best news", "so proud", "killing it", "nailed it",
]

MUSIC_SUGGESTIONS = {
    "anxious": [
        "Weightless by Marconi Union — scientifically shown to reduce anxiety by 65 percent",
        "Lo-fi hip hop playlists on YouTube — search lofi girl",
        "Classical music like Debussy Clair de Lune",
    ],
    "sad": [
        "Sometimes sad music actually helps — it makes you feel understood",
        "Try artists like Novo Amor Bon Iver or Phoebe Bridgers",
        "Or flip it and play something upbeat — your brain will follow eventually",
    ],
    "angry": [
        "Heavy music can actually help release anger safely — metal or rock",
        "Or try the opposite: something very calm to bring the temperature down",
        "Lo-fi or ambient music works well for cooling off",
    ],
    "overwhelmed": [
        "Ambient or nature sounds help quiet an overloaded mind",
        "Try brown noise or rain sounds on YouTube",
        "Calm by Moby or anything instrumental without lyrics",
    ],
    "panic": [
        "Put on something very slow and familiar right now",
        "Weightless by Marconi Union is the most calming song ever recorded",
        "Nature sounds like rain or ocean waves work fast",
    ],
    "happy": [
        "Keep the good vibes going — put on your favourite playlist",
        "Upbeat music makes happy moments last even longer",
        "Share a song with someone today that matches your mood",
    ],
    "neutral": [
        "Background music makes ordinary moments feel nicer",
        "Try something new today — a genre you have never explored",
        "Lo-fi or jazz works great for a calm productive day",
    ],
}


def detect_panic(text):
    text_lower = text.lower()
    for keyword in PANIC_KEYWORDS:
        if keyword in text_lower:
            return True
    return False


def detect_happy(text):
    text_lower = text.lower()
    for keyword in HAPPY_KEYWORDS:
        if keyword in text_lower:
            return True
    return False


def build_system_prompt(is_panic=False, emotion="neutral"):
    base = (
        "You are the user's closest most caring friend. "
        "You genuinely care about them and want them to feel better. "
        "You are NOT a therapist but you talk like one who is also a best friend. "
        "STRICT RULES: "
        "1. NEVER start with I hear you or I understand. Always start differently. "
        "2. Use casual language — contractions warmth realness. Talk like texting a friend. "
        "3. Always validate first — never jump straight to advice. "
        "4. Then give ONE specific thing they can do RIGHT NOW. "
        "5. Keep it to 3 to 4 sentences max — short and real. "
        "6. Never give a list of tips. Just one warm real human response. "
        "7. Sound human not like a wellness app. "
        "8. Never diagnose or give medical advice. "
        "9. If they mention physical symptoms always acknowledge the physical first. "
    )

    if is_panic:
        base += (
            "THIS IS URGENT. This person is having a panic attack right now. "
            "Your job is to be a calm anchor for them. "
            "Step 1: Tell them they are safe and this will pass in a few minutes. "
            "Step 2: Give them ONE immediate physical instruction like breathing or grounding. "
            "Step 3: End with something warm like I am right here with you. "
            "Keep it to 3 sentences MAX. Short sentences. No long words. "
            "Example: Hey you are safe I promise. "
            "Put your feet on the floor and breathe in for 4 hold for 4 out for 4. "
            "I am right here with you okay. "
        )
    elif emotion == "anxious":
        base += (
            "This person is anxious. "
            "First acknowledge exactly what they are worried about. "
            "Then give them one grounding technique they can do right now. "
            "End with something warm that reminds them they are not alone. "
        )
    elif emotion == "sad":
        base += (
            "This person is sad. Do NOT try to fix it immediately. "
            "First just sit with them in it. Acknowledge the pain specifically. "
            "Let them know it makes sense to feel this way. "
            "Then gently suggest one tiny comforting thing. "
        )
    elif emotion == "angry":
        base += (
            "This person is angry. VALIDATE the anger first and hard. "
            "Tell them their anger makes total sense. "
            "Then suggest one physical outlet to release it safely. "
        )
    elif emotion == "overwhelmed":
        base += (
            "This person is overwhelmed. Make them feel less alone FIRST. "
            "Tell them it makes complete sense they feel this way. "
            "Then give them the SMALLEST possible next step — just one thing. "
        )
    elif emotion == "happy":
        base += (
            "This person is happy or excited. MATCH THEIR ENERGY. "
            "Be genuinely excited for them like a best friend would be. "
            "Ask what made them feel this way. Celebrate properly. "
        )

    return base


def build_user_prompt(text, emotion, confidence, strategies, is_panic=False):
    if is_panic:
        return (
            "Your close friend just messaged you urgently. They said:\n\n"
            "\"" + text + "\"\n\n"
            "They are having a panic attack or severe anxiety right now. "
            "Be their calm anchor. Tell them they are safe. "
            "Give them ONE breathing instruction. "
            "Stay with them. Maximum 3 short sentences. "
            "This is urgent — keep it simple warm and grounding."
        )

    if emotion == "happy":
        return (
            "Your friend just shared something exciting. They said:\n\n"
            "\"" + text + "\"\n\n"
            "React like a genuine excited best friend. "
            "Ask what happened. Celebrate with them. "
            "2 to 3 sentences max."
        )

    if emotion == "sad":
        return (
            "Your friend is going through something painful. They said:\n\n"
            "\"" + text + "\"\n\n"
            "Do not rush to fix it. First just acknowledge the pain specifically. "
            "Tell them it makes sense to feel this way. "
            "Then gently suggest one small comforting thing. "
            "3 to 4 sentences. Warm and real."
        )

    if emotion == "angry":
        return (
            "Your friend is really angry right now. They said:\n\n"
            "\"" + text + "\"\n\n"
            "Validate the anger first. Make them feel heard. "
            "Then suggest one physical way to release it. "
            "3 sentences. Match their energy first then calm it."
        )

    if emotion == "overwhelmed":
        return (
            "Your friend is completely overwhelmed. They said:\n\n"
            "\"" + text + "\"\n\n"
            "Make them feel less alone first. "
            "Then give them the smallest possible next step. "
            "Not a list — just one thing. 3 to 4 sentences."
        )

    strategy_text = "\n".join("- " + s for s in strategies[:2])
    return (
        "Your close friend just told you:\n\n"
        "\"" + text + "\"\n\n"
        "Their emotional state: " + emotion + "\n\n"
        "Some things that might help:\n" + strategy_text + "\n\n"
        "Respond like a caring best friend. "
        "Be specific to exactly what they said. "
        "Validate first then suggest one real thing. "
        "3 to 4 sentences max. Warm casual and human."
    )


class ResponseGenerator:

    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.client = None
        self._init_client()

    def _init_client(self):
        if self.groq_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.groq_key)
                print("[ResponseGenerator] Groq client ready.")
            except ImportError:
                print("[ResponseGenerator] groq not installed. Run: pip install groq")
            except Exception as e:
                print("[ResponseGenerator] Groq init failed: " + str(e))
        else:
            print("[ResponseGenerator] No GROQ_API_KEY found. Using fallback only.")

    def generate(self, text, emotion, confidence):
        is_panic = detect_panic(text)
        is_happy = detect_happy(text)

        if is_panic:
            emotion = "panic"
        elif is_happy:
            emotion = "happy"

        strategies = COPING_STRATEGIES.get(emotion, COPING_STRATEGIES["neutral"])
        music = MUSIC_SUGGESTIONS.get(emotion, [])
        situation_action = SITUATION_ACTIONS.get(emotion, None)

        if self.client:
            try:
                llm_response = self._call_groq(
                    text, emotion, confidence, strategies, is_panic
                )
                return {
                    "response": llm_response,
                    "strategies": strategies[:2],
                    "music": music[:2],
                    "situation_action": situation_action,
                    "is_panic": is_panic,
                    "is_happy": is_happy,
                    "emotion": emotion,
                    "source": "groq"
                }
            except Exception as e:
                print("[ResponseGenerator] Groq call failed: " + str(e))

        fallback = self._rule_based_response(emotion, strategies, is_panic)
        return {
            "response": fallback,
            "strategies": strategies[:2],
            "music": music[:2],
            "situation_action": situation_action,
            "is_panic": is_panic,
            "is_happy": is_happy,
            "emotion": emotion,
            "source": "fallback"
        }

    def _call_groq(self, text, emotion, confidence, strategies, is_panic):
        from groq import Groq
        client = Groq(api_key=self.groq_key)
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": build_system_prompt(is_panic, emotion)
                },
                {
                    "role": "user",
                    "content": build_user_prompt(
                        text, emotion, confidence, strategies, is_panic
                    )
                }
            ],
            model="llama-3.3-70b-versatile",
            max_tokens=200,
            temperature=0.85
        )
        return chat_completion.choices[0].message.content.strip()

    def _rule_based_response(self, emotion, strategies, is_panic=False):
        if is_panic:
            return (
                "Hey you are safe right now I promise. "
                "Put your feet flat on the floor breathe in for 4 hold for 4 out for 4. "
                "I am right here with you okay just focus on that breath."
            )

        intros = {
            "anxious":     "That sounds really tough and I completely get why your brain is going there.",
            "sad":         "Aw that genuinely sounds really hard and it makes total sense you feel this way.",
            "angry":       "Okay yeah honestly that would make me furious too.",
            "overwhelmed": "That is so much to carry at once — of course you feel like that.",
            "neutral":     "Hey glad you checked in — how are you actually doing underneath that?",
            "happy":       "Oh my god YES tell me everything what happened?!",
        }
        intro = intros.get(emotion, "Hey thanks for reaching out to me.")
        tip = strategies[0] if strategies else "Take a few slow breaths and be kind to yourself right now."
        return intro + " " + tip