# Quick Start Guide

## 🚀 Fastest Way to Run the Project

### Option 1: Use the Fix and Run Script (Recommended)

```powershell
cd Part_B\backend
.\fix_and_run.ps1
```

This script will:
1. ✅ Install all dependencies
2. ✅ Download spaCy model
3. ✅ Initialize the cognitive system
4. ✅ Start the Flask backend

### Option 2: Manual Steps

#### Backend Setup

```powershell
# 1. Navigate to backend
cd Part_B\backend

# 2. Install dependencies (using system Python)
python -m pip install flask flask-cors numpy pandas scikit-learn sentence-transformers spacy networkx joblib python-dotenv

# 3. Download spaCy model
python -m spacy download en_core_web_sm

# 4. Initialize system (creates models)
python initialize_system.py

# 5. Run the app
python run_app.py
```

The backend will start on `http://localhost:5000`

#### Frontend Setup (in a new terminal)

```powershell
# 1. Navigate to frontend
cd Part_B\frontend

# 2. Install dependencies
npm install

# 3. Start React app
npm start
```

The frontend will start on `http://localhost:3000`

## 🧪 Testing the API

Once the backend is running, test it with:

```powershell
# Health check
Invoke-WebRequest -Uri http://localhost:5000/api/health -UseBasicParsing

# Test query
$body = @{query="Explain quantum computing"} | ConvertTo-Json
Invoke-WebRequest -Uri http://localhost:5000/api/query -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
```

## 📝 Example Queries

1. "Explain the basics of quantum computing and show me how it could be relevant for solving problems in Uganda"
2. "Recommend resources for learning machine learning"
3. "What is blockchain and how can it be used in supply chain management?"

## ⚠️ Troubleshooting

### Issue: Module not found
**Solution**: Install dependencies using system Python:
```powershell
python -m pip install -r requirements.txt
```

### Issue: spaCy model not found
**Solution**: Download the model:
```powershell
python -m spacy download en_core_web_sm
```

### Issue: Port already in use
**Solution**: Change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Issue: CORS errors
**Solution**: Make sure Flask-CORS is installed and the backend is running

## ✅ Success Indicators

- Backend shows: "Cognitive components initialized!"
- Backend shows: "Running on http://0.0.0.0:5000"
- Frontend loads without errors
- API health check returns: `{"status": "healthy"}`






















