FROM python:3.11-slim

# -------------------------
# ENV
# -------------------------
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HF_HOME=/models/huggingface
ENV TRANSFORMERS_CACHE=/models/huggingface

# -------------------------
# System deps
# -------------------------
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# -------------------------
# Python deps via uv
# -------------------------
RUN pip install --no-cache-dir uv

WORKDIR /app

# ⚠️ context is already inference/
COPY pyproject.toml uv.lock* ./
RUN uv pip install --system .

# -------------------------
# App code
# -------------------------
COPY app.py .
COPY model.py .

# -------------------------
# Expose API
# -------------------------
EXPOSE 8000

# -------------------------
# Run FastAPI (single worker, CPU safe)
# -------------------------
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
