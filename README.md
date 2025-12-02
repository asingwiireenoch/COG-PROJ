# Personalized Educational Recommender - Cognitive Computing Project

## Project Overview
This project implements a cognitive agent for personalized educational recommendations, specifically designed to help students understand complex topics and their relevance to local Ugandan contexts.

## Scenario
**Scenario 3: Personalized Educational Recommender**

A Computing student preparing for final exams struggles with quantum computing. They query: "Explain the basics of quantum computing and show me how it could be relevant for solving problems in Uganda."

The cognitive agent:
- Perceives the query
- Understands the academic concept and local context requirement
- Reasons over its content database
- Recommends a personalized learning path (videos, articles, quizzes)

## Four Cognitive Pillars

1. **Understand**: Deep NLP to interpret academic queries and extract learning intent
2. **Reason**: Knowledge graph-based reasoning to match concepts with learning resources
3. **Learn**: Feedback mechanism to refine recommendations based on user interactions
4. **Interact**: Natural language interface for clear, context-aware communication

## Project Structure

```
COG-PROJ/
├── Part_A/                    # Problem Analysis & System Design
│   ├── A1_Problem_Analysis.md
│   ├── A2_System_Architecture.md
│   └── A3_Implementation_Plan.md
├── Part_B/                    # Cognitive System Implementation
│   ├── notebooks/             # Jupyter notebooks for development
│   │   ├── B1_Data_Pipeline.ipynb
│   │   ├── B2_Understanding_Engine.ipynb
│   │   └── B2_Knowledge_Graph.ipynb
│   ├── backend/               # Flask API
│   │   ├── app.py
│   │   ├── models/
│   │   ├── services/
│   │   └── requirements.txt
│   └── frontend/              # React application
│       ├── src/
│       ├── package.json
│       └── public/
├── Part_C/                    # Evaluation & Deliverables
│   ├── C1_Evaluation_Report.md
│   ├── C2_Ethical_Analysis.md
│   └── C3_Final_Report.md
├── data/                      # Datasets and processed data
├── models/                    # Trained model files
└── docs/                      # Additional documentation
```

## Setup Instructions

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

## Technologies Used
- **Backend**: Flask, Python, NLP libraries (spaCy, transformers), NetworkX (Knowledge Graphs)
- **Frontend**: React, Axios
- **ML/NLP**: Sentence transformers, scikit-learn
- **Data Processing**: Pandas, NumPy

## Author
[Your Name]
Uganda Christian University
DSC3112 - Cognitive Computing
Advent 2025 Semester










