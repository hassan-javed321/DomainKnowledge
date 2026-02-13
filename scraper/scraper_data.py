import requests
from bs4 import BeautifulSoup
import json
from pathlib import Path

# =====================
# FORCE PROJECT ROOT
# =====================

# independent path for any OS, using pathlib
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# =====================
# Configuration
# =====================

TERMS = [
    "Lithology",
    "Stratigraphy",
    "Sedimentary_basin",
    "Seismic_reflection",
    "Porosity",
    "Permeability_(earth_sciences)",
    "Tectonic_plate"
]

# Wikipedia URL template for scraping. The term will be inserted into the URL.
BASE_URL = "https://en.wikipedia.org/wiki/{}"


BASE_DATA_DIR = PROJECT_ROOT / "shared_data"
RAW_DATA_DIR = BASE_DATA_DIR / "raw_data"
OUTPUT_FILE = RAW_DATA_DIR / "data.json"

# sometimes Wikipedia blocks requests without a user-agent, so use headers to mimic a browser
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9"
}

# =====================
# Scraping Logic
# =====================

dataset = []

for term in TERMS:
    url = BASE_URL.format(term)
    print(f"Scraping: {url}")

    response = requests.get(url, headers=HEADERS, timeout=10)
    print("STATUS:", response.status_code)

    if not response.ok:
        print(f"Failed to fetch {url}")
        continue

    soup = BeautifulSoup(response.text, "html.parser")
    paragraphs = soup.find_all("p")

    for p in paragraphs:
        text = p.get_text(strip=True)
# check if text is too short to be meaningful
        if len(text) < 100:
            continue

# json format
        dataset.append({
            "term": term,
            "source": url,
            "text": text
        })

# =====================
# Save Output
# =====================

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(dataset, f, ensure_ascii=False, indent=2)

print(f"Saved {len(dataset)} records to: {OUTPUT_FILE}")
