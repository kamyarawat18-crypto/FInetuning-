from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.main import MentalWellnessAssistant

app = FastAPI(
    title="Mental Wellness Assistant API",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

assistant = MentalWellnessAssistant()


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)


class AnalyzeResponse(BaseModel):
    emotion: str
    confidence: float
    response: str
    strategies: list
    music: list
    situation_action: dict | None
    is_panic: bool
    is_happy: bool
    insight: str | None
    is_crisis: bool


@app.get("/")
def root():
    return {"message": "Mental Wellness Assistant API v3 running."}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):
    try:
        result = assistant.analyze(request.text)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/memory")
def clear_memory():
    assistant.memory.clear()
    return {"message": "Memory cleared."}