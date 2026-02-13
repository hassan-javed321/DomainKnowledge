# 🌍 Geoscience LLM Pipeline

End-to-end automated pipeline for training and serving a domain-specific Geoscience Large Language Model (LLM) using LoRA fine-tuning.

This project demonstrates:

- 🔎 Web scraping (domain data collection)
- 🧹 Data preprocessing & balancing
- 🧠 LoRA fine-tuning on TinyLlama
- 🚀 FastAPI inference backend
- 💬 Angular chatbot frontend
- 🐳 Fully containerized Docker architecture
- 📦 Local Docker registry automation
- ⚙️ Sequential pipeline orchestration

---

# 🏗️ Architecture Overview

Scraper → Trainer → Inference → Frontend

Each stage runs in its own Docker container.

### 1️⃣ Scraper
- Collects geoscience-related content
- Saves raw data → `/shared_data/raw_data/data.json`

### 2️⃣ Trainer
- Cleans and balances dataset
- Fine-tunes base model using LoRA
- Saves adapter → `/shared_data/models/lora_adapter`

### 3️⃣ Inference (FastAPI)
- Loads base model + LoRA adapter
- Exposes REST API on port 8000
- Handles concurrent requests safely (thread lock)

### 4️⃣ Frontend (Angular)
- Chatbot-style UI
- Communicates with backend via REST API
- Runs on port 4200

---

# 📁 Project Structure

DomainKnowledge/
│
├── scraper/
├── trainer/
├── inference/
├── frontend/
├── shared_data/
├── docker-compose.yml
├── run_pipeline.ps1
└── README.md

---

# 🚀 How To Run (Recommended Way)

## ✅ Run Full Automated Pipeline

From project root:

```powershell
.\run_pipeline.ps1
