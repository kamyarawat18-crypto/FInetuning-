# Mental Wellness Assistant

A portfolio-quality AI wellness companion. NOT a therapist.

## Setup

```bash
# 1. Clone and create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 4. Start the API server
uvicorn api.server:app --reload --port 8000

# 5. (Optional) Start the UI in a new terminal
streamlit run ui/streamlit_app.py

# 6. (Optional) Fine-tune the DistilBERT classifier
python training/finetune_distilbert.py
```

## Test the API

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "I feel really anxious about my presentation tomorrow"}'
```

## Architecture

- **Layer 1** — Emotion detection: TF-IDF + LogReg (fast) or DistilBERT (accurate)
- **Layer 2** — Response generation: Claude API + rule-based fallback
- **Layer 3** — Safety filter: Always runs first, detects crisis language
- **Layer 4** — Memory: JSON-backed, last 5 interactions + pattern insights

## LLM vs Fine-tuned model — when to use which

| Use LLM (Claude) | Use fine-tuned model |
|---|---|
| Nuanced, contextual responses | Offline / no API key |
| Open-ended conversations | Sub-200ms latency required |
| Blending strategies naturally | Controlled, templated output |
| Production MVP | Edge deployment |