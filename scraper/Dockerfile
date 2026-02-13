FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ---- system deps ----
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ---- install uv ----
RUN pip install --no-cache-dir uv

WORKDIR /app

# ---- install python deps ----
COPY scraper/pyproject.toml scraper/uv.lock* ./
RUN uv pip install --system .

# ---- copy code ----
COPY scraper/scraper_data.py .

# ---- run scraper ----
CMD ["python", "scraper_data.py"]
