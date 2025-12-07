# PowerShell script to fix and run the application

Write-Host "=== Educational Recommender - Setup and Run ===" -ForegroundColor Cyan
Write-Host ""

# Step 1: Install dependencies using system Python
Write-Host "Step 1: Installing dependencies..." -ForegroundColor Yellow
python -m pip install --quiet --upgrade pip
python -m pip install --quiet flask flask-cors numpy pandas scikit-learn sentence-transformers spacy networkx joblib python-dotenv

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error installing dependencies!" -ForegroundColor Red
    exit 1
}

Write-Host "Dependencies installed!" -ForegroundColor Green
Write-Host ""

# Step 2: Download spaCy model if needed
Write-Host "Step 2: Checking spaCy model..." -ForegroundColor Yellow
python -m spacy download en_core_web_sm --quiet 2>&1 | Out-Null
Write-Host "spaCy model ready!" -ForegroundColor Green
Write-Host ""

# Step 3: Initialize system (create models)
Write-Host "Step 3: Initializing cognitive system..." -ForegroundColor Yellow
python initialize_system.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "Warning: System initialization had issues, but continuing..." -ForegroundColor Yellow
}
Write-Host ""

# Step 4: Run the application
Write-Host "Step 4: Starting Flask application..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Backend will run on: http://localhost:5000" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python run_app.py






















