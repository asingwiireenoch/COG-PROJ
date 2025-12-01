# Setup Instructions

## Prerequisites

- Python 3.8 or higher
- Node.js 14 or higher
- npm or yarn
- Git

## Backend Setup

### 1. Navigate to backend directory
```bash
cd Part_B/backend
```

### 2. Create virtual environment
```bash
python -m venv venv
```

### 3. Activate virtual environment

**Windows PowerShell:**
```powershell
# Option 1: Use the activation script (bypasses execution policy)
.\activate_venv.ps1

# Option 2: Direct activation (if execution policy allows)
venv\Scripts\Activate.ps1

# Option 3: Use venv Python directly (no activation needed)
.\venv\Scripts\python.exe app.py
```

**Windows Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Note**: If you get execution policy errors in PowerShell, you can:
1. Use the `activate_venv.ps1` script provided
2. Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
3. Or use the venv Python directly without activating

### 4. Install dependencies

**Option 1: Use the installation script (recommended for PowerShell)**
```powershell
.\install_requirements.ps1
```

**Option 2: Manual installation**
```powershell
# Using venv Python directly (no activation needed)
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# Or if virtual environment is activated:
pip install -r requirements.txt
```

### 5. Download spaCy model
```bash
python -m spacy download en_core_web_sm
```

### 6. Run data pipeline notebooks first
Before running the backend, you need to generate the data and models:

1. Open and run `Part_B/notebooks/B1_Data_Pipeline.ipynb`
2. Open and run `Part_B/notebooks/B2_Understanding_Engine.ipynb`
3. Open and run `Part_B/notebooks/B2_Knowledge_Graph.ipynb`

This will create:
- `data/educational_content.json`
- `models/understanding_engine.pkl`
- `models/content_embeddings.npy`
- `models/knowledge_graph.json`

### 7. Run Flask server

**Option 1: Using venv Python directly (no activation needed)**
```powershell
.\venv\Scripts\python.exe app.py
```

**Option 2: After activating virtual environment**
```powershell
python app.py
```

The backend will run on `http://localhost:5000`

## Frontend Setup

### 1. Navigate to frontend directory
```bash
cd Part_B/frontend
```

### 2. Install dependencies
```bash
npm install
```

### 3. Start development server
```bash
npm start
```

The frontend will run on `http://localhost:3000`

## Running the Complete System

1. **Start Backend**: 
   ```bash
   cd Part_B/backend
   python app.py
   ```

2. **Start Frontend** (in a new terminal):
   ```bash
   cd Part_B/frontend
   npm start
   ```

3. **Access Application**: Open browser to `http://localhost:3000`

## Testing the System

### Example Queries

1. "Explain the basics of quantum computing and show me how it could be relevant for solving problems in Uganda"
2. "Recommend resources for learning machine learning"
3. "What is blockchain and how can it be used in supply chain management?"

### API Endpoints

- `GET /api/health` - Health check
- `POST /api/query` - Process query through understanding engine
- `POST /api/recommend` - Get personalized recommendations
- `GET /api/concepts/{concept_name}` - Get concept information
- `POST /api/feedback` - Submit user feedback

## Troubleshooting

### Backend Issues

**Import errors**: Make sure virtual environment is activated and all dependencies are installed.

**Model not found**: Run the notebooks first to generate models.

**Port already in use**: Change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Frontend Issues

**Module not found**: Run `npm install` again.

**API connection error**: Make sure backend is running on port 5000.

**CORS errors**: Backend has CORS enabled, but check if Flask-CORS is installed.

## Project Structure

```
COG-PROJ/
├── Part_A/              # Problem Analysis & Design
├── Part_B/
│   ├── notebooks/       # Jupyter notebooks
│   ├── backend/         # Flask API
│   └── frontend/        # React app
├── Part_C/              # Evaluation & Documentation
├── data/                # Processed data (generated)
├── models/              # Trained models (generated)
└── README.md
```

## Notes

- The system uses example educational content for demonstration
- In production, integrate with real educational platforms
- Knowledge graph will expand as more content is added
- User feedback is stored in `data/user_feedback.json`

