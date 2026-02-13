import json
import os
import random
import re
from collections import defaultdict

import spacy

# =========================
# Configuration
# =========================

MIN_CHARS = 80
SAMPLES_PER_CLASS = 15
RANDOM_SEED = 42

random.seed(RANDOM_SEED)

# Load spaCy English model
nlp = spacy.load("en_core_web_sm")

# Resolve project root
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

RAW_DATA_PATH = os.path.join(
    PROJECT_ROOT,
    "shared_data",
    "raw_data",
    "data.json"
)

OUTPUT_DIR = os.path.join(
    PROJECT_ROOT,
    "shared_data",
    "processed"
)

PROCESSED_FILE = "processed_data.json"
TRAIN_FILE = "train_data.json"

# =========================
# Text cleaning function
# =========================

def clean_text(text: str) -> str:
    # Remove HTML tags
    text = re.sub(r"<.*?>", "", text)

    # Remove Wikipedia citations [1], [23]
    text = re.sub(r"\[\d+\]", "", text)

    # Lowercase
    text = text.lower()

    # Remove punctuation and symbols (keep letters & spaces)
    text = re.sub(r"[^a-z\s]", " ", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # spaCy processing
    doc = nlp(text)

    tokens = [
        token.text
        for token in doc
        if not token.is_stop and len(token.text) > 2
    ]

    return " ".join(tokens)

# =========================
# Load raw data
# =========================

if not os.path.exists(RAW_DATA_PATH):
    raise FileNotFoundError(f"Raw data not found at {RAW_DATA_PATH}")

with open(RAW_DATA_PATH, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

print(f"Loaded {len(raw_data)} raw paragraphs")

# =========================
# Clean + filter
# =========================

grouped_by_term = defaultdict(list)
processed_all = []

for item in raw_data:
    term = item.get("term")
    text = item.get("text", "")

    if not term or not text:
        continue

    cleaned = clean_text(text)

    if len(cleaned) < MIN_CHARS:
        continue

    grouped_by_term[term].append(cleaned)
    processed_all.append({"text": cleaned})

# =========================
# Save full processed data
# =========================

os.makedirs(OUTPUT_DIR, exist_ok=True)

processed_path = os.path.join(OUTPUT_DIR, PROCESSED_FILE)
with open(processed_path, "w", encoding="utf-8") as f:
    json.dump(processed_all, f, ensure_ascii=False, indent=2)

print(f"Saved cleaned dataset → {processed_path}")

# =========================
# Balance dataset
# =========================

balanced_samples = []

for term, texts in grouped_by_term.items():
    if len(texts) <= SAMPLES_PER_CLASS:
        selected = texts
    else:
        selected = random.sample(texts, SAMPLES_PER_CLASS)

    for t in selected:
        balanced_samples.append({"text": t})

    print(f"{term:30s} → {len(selected)} samples")

# =========================
# Shuffle + save training data
# =========================

random.shuffle(balanced_samples)

train_path = os.path.join(OUTPUT_DIR, TRAIN_FILE)
with open(train_path, "w", encoding="utf-8") as f:
    json.dump(balanced_samples, f, ensure_ascii=False, indent=2)

print(f"\nSaved balanced training data → {train_path}")
print(f"Total training samples: {len(balanced_samples)}")
