# Task A2: System Architecture & Cognitive Design
## MILESTONE ONE - Part A [10 Marks]

**Milestone:** System Blueprint & Data Pipeline  
**Component:** Problem Analysis & System Design  
**Status:** ✅ Complete

## 1. System Architecture Overview

### 1.1 High-Level Architecture

The system follows a three-tier architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│                    (React Frontend)                          │
│  - User Interface                                            │
│  - Query Input                                               │
│  - Recommendation Display                                    │
│  - Learning Path Visualization                               │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST API
┌──────────────────────▼──────────────────────────────────────┐
│                    APPLICATION LAYER                         │
│                    (Flask Backend)                           │
│  - API Endpoints                                             │
│  - Request Routing                                           │
│  - Response Formatting                                        │
│  - Session Management                                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                  COGNITIVE PROCESSING LAYER                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Understand  │  │   Reason     │  │   Learn      │      │
│  │   Module     │→ │   Module     │← │   Module     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │             │
│         └──────────────────┴──────────────────┘             │
│                            │                                 │
│                  ┌─────────▼─────────┐                      │
│                  │  Interact Module   │                      │
│                  │  (Response Gen)    │                      │
│                  └────────────────────┘                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                      DATA LAYER                              │
│  - Knowledge Graph (Neo4j/NetworkX)                          │
│  - Educational Content Database                              │
│  - User Interaction Logs                                    │
│  - Trained ML Models                                         │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 Component Breakdown

#### Frontend (React)
- **Components**:
  - QueryInput: Natural language query interface
  - RecommendationDisplay: Shows learning path recommendations
  - ConceptVisualization: Visual representation of knowledge graph
  - FeedbackCollector: User feedback for learning module

#### Backend (Flask)
- **Core Cognitive API Endpoints**:
  - `GET /api/health` - Health check endpoint
  - `POST /api/query` - Process user queries through understanding pipeline
  - `POST /api/recommend` - Get personalized learning recommendations
  - `POST /api/answer` - Get direct answers from knowledge sources
  - `POST /api/all-solutions` - Get combined recommendations and direct answers
  - `GET /api/concepts/<concept_name>` - Get concept information from knowledge graph
  - `POST /api/feedback` - Submit user feedback for learning module
  - `GET /api/learning/insights` - Get learning insights and analytics
  
- **Authentication Endpoints**:
  - `POST /api/auth/register` - User registration
  - `POST /api/auth/login` - User login with JWT tokens
  - `POST /api/auth/refresh` - Refresh access token
  - `POST /api/auth/logout` - User logout
  - `GET /api/me` - Get current user profile (requires auth)
  
- **Quiz Management Endpoints** (Admin):
  - `GET /api/quizzes` - List all quizzes
  - `GET /api/quizzes/<quiz_id>` - Get specific quiz
  - `POST /api/quizzes` - Create new quiz (requires auth)
  - `PUT /api/quizzes/<quiz_id>` - Update quiz (requires auth)
  - `DELETE /api/quizzes/<quiz_id>` - Delete quiz (requires auth)
  
- **Data Management**:
  - `POST /api/data/enrich` - Enrich educational content from open sources (requires auth)

#### Cognitive Processing Layer
- **Understand Module** (`understanding_engine.py`, `semantic_engine.py`):
  - Intent Classification: MultinomialNB classifier for query intent (explain, recommend, compare, apply, learn)
  - Entity Extraction: spaCy-based NER for academic concepts, named entities, noun phrases
  - Semantic Embedding: Sentence-BERT (all-MiniLM-L6-v2) for semantic understanding
  - Context Detection: Identifies local context requirements (e.g., "Uganda", "local")
  - Learning Level Detection: Determines user's learning level (beginner, intermediate, advanced)
  
- **Reason Module** (`reasoning_engine.py`, `knowledge_graph.py`):
  - Knowledge Graph Engine: NetworkX-based directed graph for concept relationships
  - Content Matching: Vector similarity search using semantic embeddings
  - Path Builder: Graph traversal algorithm for learning path construction with prerequisites
  - Relevance Scorer: Multi-factor scoring (semantic similarity, local context, difficulty level)
  - Query Answering: Direct answer extraction from knowledge sources (`query_answering.py`)
  
- **Learn Module** (`learning_service.py`):
  - Feedback Logger: Tracks user interactions, ratings, and completion status
  - Weight Updater: Adjusts recommendation scores based on user feedback
  - Performance Monitor: Tracks recommendation effectiveness and learning insights
  - Concept Popularity: Monitors which concepts are most frequently queried
  - Resource Rating Aggregation: Maintains average ratings for learning resources
  
- **Interact Module** (integrated in `reasoning_engine.py`):
  - Response Generator: Natural language explanations for recommendations
  - Learning Path Summary: Creates structured learning sequences
  - Explanation Builder: Human-readable reasoning explanations
  - UI Adapter: Formats responses for frontend display

## 2. Cognitive Processing Pipeline

### 2.1 Detailed Pipeline Diagram

```
USER QUERY INPUT
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER                          │
│  - Query Preprocessing                                       │
│  - Text Normalization                                        │
│  - Language Detection                                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              PILLAR 1: UNDERSTAND                            │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 1.1: Intent Classification                    │    │
│  │  - Classify query intent (explain, recommend, etc.) │    │
│  └────────────────────────────────────────────────────┘    │
│                       │                                      │
│                       ▼                                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 1.2: Entity Extraction                       │    │
│  │  - Extract academic concepts (e.g., "quantum")     │    │
│  │  - Extract context requirements ("Uganda")         │    │
│  │  - Extract learning level indicators               │    │
│  └────────────────────────────────────────────────────┘    │
│                       │                                      │
│                       ▼                                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 1.3: Semantic Understanding                  │    │
│  │  - Embed query using sentence transformers         │    │
│  │  - Extract semantic meaning                        │    │
│  │  - Identify knowledge gaps                         │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              PILLAR 2: REASON                                │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 2.1: Knowledge Graph Query                   │    │
│  │  - Map entities to knowledge graph nodes           │    │
│  │  - Find related concepts                           │    │
│  │  - Identify prerequisite relationships             │    │
│  └────────────────────────────────────────────────────┘    │
│                       │                                      │
│                       ▼                                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 2.2: Content Matching                        │    │
│  │  - Semantic similarity search in content DB        │    │
│  │  - Filter by learning level                        │    │
│  │  - Rank by relevance and local context             │    │
│  └────────────────────────────────────────────────────┘    │
│                       │                                      │
│                       ▼                                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 2.3: Learning Path Construction              │    │
│  │  - Build sequential learning path                  │    │
│  │  - Include prerequisites                           │    │
│  │  - Add local context resources                     │    │
│  │  - Optimize for learning efficiency                │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              PILLAR 3: LEARN                                 │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 3.1: Feedback Collection                      │    │
│  │  - Collect user interactions                        │    │
│  │  - Track recommendation clicks                      │    │
│  │  - Monitor learning path completion                 │    │
│  └────────────────────────────────────────────────────┘    │
│                       │                                      │
│                       ▼                                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 3.2: Model Refinement                        │    │
│  │  - Update recommendation weights                    │    │
│  │  - Refine knowledge graph relationships            │    │
│  │  - Adjust similarity thresholds                    │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              PILLAR 4: INTERACT                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 4.1: Response Generation                     │    │
│  │  - Generate natural language explanation           │    │
│  │  - Create learning path summary                    │    │
│  │  - Explain recommendation reasoning                │    │
│  └────────────────────────────────────────────────────┘    │
│                       │                                      │
│                       ▼                                      │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Step 4.2: Context-Aware Presentation              │    │
│  │  - Format for user's learning style                │    │
│  │  - Highlight local relevance                       │    │
│  │  - Provide interactive elements                    │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
              USER RECOMMENDATION OUTPUT
```

### 2.2 Mapping to Cognitive Pillars

#### UNDERSTAND Pillar Components:
1. **Intent Classifier**: BERT-based model for query intent classification
2. **Named Entity Recognizer (NER)**: spaCy model to extract concepts and context
3. **Semantic Embedder**: Sentence-BERT for semantic understanding
4. **Context Analyzer**: Identifies local context requirements

#### REASON Pillar Components:
1. **Knowledge Graph Engine**: NetworkX-based graph for concept relationships
2. **Content Matcher**: Vector similarity search using embeddings
3. **Path Builder**: Graph traversal algorithm for learning path construction
4. **Relevance Scorer**: Multi-factor scoring (semantic, local context, difficulty)

#### LEARN Pillar Components:
1. **Feedback Logger**: Tracks user interactions and outcomes
2. **Weight Updater**: Adjusts recommendation model weights
3. **Graph Refiner**: Updates knowledge graph based on user behavior
4. **Performance Monitor**: Tracks recommendation effectiveness

#### INTERACT Pillar Components:
1. **Response Generator**: Template-based NLG with reasoning explanations
2. **Visualization Creator**: Generates concept maps and learning paths
3. **Explanation Builder**: Creates human-readable reasoning explanations
4. **UI Adapter**: Formats responses for frontend display

## 3. Service Architecture

### 3.1 Backend Service Structure

The cognitive processing layer is implemented as modular services:

```
Part_B/backend/services/
├── understanding_engine.py    # UNDERSTAND pillar
│   ├── IntentClassifier       # Query intent classification
│   └── EntityExtractor        # Concept and entity extraction
├── semantic_engine.py         # UNDERSTAND pillar
│   └── SemanticEngine        # Semantic embeddings (Sentence-BERT)
├── knowledge_graph.py         # REASON pillar
│   └── KnowledgeGraph        # NetworkX-based knowledge graph
├── reasoning_engine.py        # REASON pillar
│   └── ReasoningEngine       # Recommendation and path building
├── learning_service.py        # LEARN pillar
│   └── LearningService       # Feedback processing and adaptation
├── query_answering.py         # REASON/INTERACT pillar
│   └── QueryAnsweringService # Direct answer extraction
├── data_enrichment.py         # Data management
│   └── DataEnrichmentService  # Content enrichment from open sources
└── auth_service.py            # Authentication
    └── JWT-based auth         # User registration, login, token management
```

### 3.2 Service Interactions

```
User Query
    │
    ▼
[Understanding Engine] → Intent + Entities + Embedding
    │
    ▼
[Semantic Engine] → Query Embedding
    │
    ▼
[Knowledge Graph] → Concept Relationships
    │
    ▼
[Reasoning Engine] → Recommendations + Learning Path
    │
    ▼
[Query Answering Service] → Direct Answers (optional)
    │
    ▼
[Learning Service] → Score Adjustment (based on feedback)
    │
    ▼
Response Generation → Formatted Output
    │
    ▼
User Feedback → [Learning Service] → Model Refinement
```

## 4. Data Flow Architecture

### 3.1 Query Processing Flow

```
User Query → Frontend → Flask API → Understand Module
                                              │
                                              ▼
                                    Intent + Entities + Embedding
                                              │
                                              ▼
                                    Reason Module (Knowledge Graph)
                                              │
                                              ▼
                                    Content Matching + Path Building
                                              │
                                              ▼
                                    Interact Module (Response Generation)
                                              │
                                              ▼
                                    Frontend Display
                                              │
                                              ▼
                                    User Feedback → Learn Module
```

### 3.2 Knowledge Graph Structure

```
Concept Nodes:
  - Academic Concepts (e.g., "Quantum Computing", "Machine Learning")
  - Local Context (e.g., "Uganda Agriculture", "Kampala Logistics")
  - Learning Resources (e.g., "Video: Quantum Basics", "Article: Qubits")

Relationships:
  - PREREQUISITE: "Linear Algebra" → PREREQUISITE → "Quantum Computing"
  - RELATED_TO: "Quantum Computing" → RELATED_TO → "Cryptography"
  - APPLIES_TO: "Quantum Computing" → APPLIES_TO → "Optimization"
  - RELEVANT_IN: "Optimization" → RELEVANT_IN → "Uganda Agriculture"
  - EXPLAINS: "Video: Quantum Basics" → EXPLAINS → "Quantum Computing"
```

## 5. Technology Stack

### 4.1 Frontend
- **React**: UI framework
- **Axios**: HTTP client
- **React Router**: Navigation
- **Material-UI / Ant Design**: UI components
- **D3.js / vis.js**: Knowledge graph visualization

### 4.2 Backend
- **Flask**: Web framework
- **Flask-CORS**: Cross-origin resource sharing
- **SQLAlchemy**: Database ORM (optional)
- **Redis**: Caching (optional)

### 4.3 Cognitive Processing
- **spaCy**: NLP and Named Entity Recognition (en_core_web_sm model)
- **sentence-transformers**: Semantic embeddings (all-MiniLM-L6-v2 model)
- **scikit-learn**: ML utilities (TfidfVectorizer, MultinomialNB for intent classification)
- **NetworkX**: Knowledge graph implementation (directed graph for concept relationships)
- **numpy/pandas**: Data processing and numerical operations
- **PyJWT**: JWT token generation and validation for authentication
- **wikipedia/beautifulsoup4/requests**: Data enrichment from open sources

### 4.4 Data Storage
- **JSON files**: 
  - `educational_content.json`: Educational content metadata
  - `user_feedback.json`: User feedback and interaction logs
  - `users.json`: User authentication data
  - `quizzes.json`: Quiz content and metadata
  - `concept_info.json`: Concept information and relationships
- **Pickle files**: 
  - `understanding_engine.pkl`: Trained intent classifier and entity extractor
  - Model embeddings and weights
- **GraphML/JSON**: Knowledge graph serialization (`knowledge_graph.graphml`, `knowledge_graph.json`)

## 6. API Design

### 5.1 Core Cognitive Endpoints

**POST /api/query**
- **Purpose**: Process user query through understanding pipeline
- **Input**: `{"query": "Explain quantum computing and show relevance to Uganda"}`
- **Output**: 
  ```json
  {
    "query": "...",
    "intent": "explain",
    "intent_confidence": 0.85,
    "concepts": ["quantum computing"],
    "key_words": ["quantum", "computing", "uganda"],
    "requires_local_context": true,
    "learning_level": "intermediate",
    "embedding": [...],
    "noun_phrases": [...],
    "named_entities": [...]
  }
  ```

**POST /api/recommend**
- **Purpose**: Get personalized learning recommendations
- **Input**: `{"query": "...", "query_embedding": [...], "concepts": [...], "requires_local_context": true, "learning_level": "intermediate"}`
- **Output**: 
  ```json
  {
    "query": "...",
    "recommendations": [...],
    "learning_path": [...],
    "explanation": "...",
    "total_results": 10
  }
  ```

**POST /api/answer**
- **Purpose**: Get direct answers from knowledge sources
- **Input**: `{"query": "What is quantum computing?"}`
- **Output**: 
  ```json
  {
    "query": "...",
    "answers": [...],
    "key_words": [...],
    "technical_terms": [...]
  }
  ```

**POST /api/all-solutions**
- **Purpose**: Get combined recommendations and direct answers
- **Input**: `{"query": "...", "embedding": [...], "concepts": [...], "requires_local_context": true, "learning_level": "intermediate"}`
- **Output**: 
  ```json
  {
    "query": "...",
    "total_solutions": 15,
    "solutions": [...],
    "key_words": [...],
    "technical_terms": [...]
  }
  ```

**GET /api/concepts/{concept_name}**
- **Purpose**: Get concept information from knowledge graph
- **Output**: 
  ```json
  {
    "concept": "...",
    "related": [...],
    "prerequisites": [...],
    "resources": [...]
  }
  ```

**POST /api/feedback**
- **Purpose**: Submit user feedback for learning module (LEARN pillar)
- **Input**: `{"recommendation_id": "...", "rating": 5, "completed": true, "feedback": "...", "concepts": [...], "intent": "...", "learning_level": "intermediate"}`
- **Output**: `{"status": "success", "message": "...", "feedback_id": 1}`

**GET /api/learning/insights**
- **Purpose**: Get learning insights and analytics (LEARN pillar)
- **Output**: 
  ```json
  {
    "total_feedback": 10,
    "average_rating": 4.2,
    "popular_concepts": [...],
    "learning_level_distribution": {...},
    "intent_success_rates": {...}
  }
  ```

## 7. Security and Scalability Considerations

### 6.1 Security
- Input validation and sanitization
- Rate limiting on API endpoints
- CORS configuration
- Error handling without exposing internals

### 6.2 Scalability
- Caching of frequent queries
- Asynchronous processing for heavy computations
- Model loading optimization
- Database indexing for content search

## 8. Cognitive Architecture Validation

This architecture explicitly implements all four cognitive pillars:

✅ **Understand**: NLP pipeline extracts meaning from unstructured queries
✅ **Reason**: Knowledge graph enables semantic reasoning about concepts
✅ **Learn**: Feedback loop refines recommendations over time
✅ **Interact**: Natural language generation provides clear explanations

The system demonstrates true cognitive behavior by:
- Understanding context and ambiguity in queries
- Reasoning over structured knowledge
- Learning from user interactions
- Communicating complex reasoning clearly






