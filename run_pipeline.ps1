Write-Host "==============================="
Write-Host "🚀 Starting Geoscience Pipeline"
Write-Host "==============================="

# STEP 1 — SCRAPER
Write-Host "🧱 Step 1: Running Scraper..."
docker compose up scraper --abort-on-container-exit

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Scraper failed. Stopping pipeline."
    exit 1
}

# STEP 2 — TRAINER
Write-Host "🧠 Step 2: Running Trainer..."
docker compose up trainer --abort-on-container-exit

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Trainer failed. Stopping pipeline."
    exit 1
}

# STEP 3 — INFERENCE + FRONTEND
Write-Host "🌐 Step 3: Starting Inference & Frontend..."
docker compose up -d inference frontend

Write-Host "==============================="
Write-Host "✅ Pipeline completed successfully"
Write-Host "🌍 Frontend: http://localhost:4200"
Write-Host "🤖 API: http://localhost:8000/docs"
Write-Host "==============================="
