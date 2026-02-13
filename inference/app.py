from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import threading

from model import load_model, generate_text, model, tokenizer

app = FastAPI(title="Geoscience LLM Inference API")

# =========================
# GLOBAL LOCK (CPU SAFE)
# =========================
inference_lock = threading.Lock()

# =========================
# CORS (Angular support)
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# Request schema
# =========================
class PromptRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="User query for geoscience LLM"
    )

# =========================
# Startup: model validation
# =========================
@app.on_event("startup")
def startup_event():
    load_model()
    print("✅ Model loaded and ready for inference")

# =========================
# Health check
# =========================
@app.get("/health")
def health():
    return {"status": "ok"}

# =========================
# Inference endpoint
# =========================
@app.post("/generate")
def generate(req: PromptRequest):
    try:
        # 🔒 SERIALIZE MODEL ACCESS
        with inference_lock:
            response = generate_text(req.prompt)

        return {
            "prompt": req.prompt,
            "response": response
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Inference failed. Please try again."
        )
