import json
import os
from collections import Counter

# 📍 Absolute path based on this file location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

DATA_PATH = os.path.join(
    PROJECT_ROOT,
    "shared_data",
    "raw_data",
    "data.json"
)

print(f"🔍 Looking for data file at:\n{DATA_PATH}\n")

# ✅ Safety check
if not os.path.exists(DATA_PATH):
    print("❌ data.json file NOT found.")
    print("👉 Please run scraper_data.py first and ensure data is saved correctly.")
    exit(1)

# Load data
with open(DATA_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

term_counter = Counter()

for item in data:
    term_counter[item["term"]] += 1

print("📊 Term-wise paragraph count:\n")
for term, count in term_counter.items():
    print(f"{term:30s} → {count}")
