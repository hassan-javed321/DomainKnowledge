FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ---- system deps ----
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ---- install uv ----
RUN pip install --no-cache-dir uv

WORKDIR /app

# ---- install python deps ----
COPY trainer/pyproject.toml trainer/uv.lock* ./
RUN uv pip install --system .

# ---- install spacy model ----
RUN python -m spacy download en_core_web_sm

# ---- copy code ----
COPY trainer/preprocess_data.py .
COPY trainer/train_lora.py .

# ---- run pipeline ----
CMD ["bash", "-c", "python preprocess_data.py && python train_lora.py"]
