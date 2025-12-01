# Task A2: System Architecture & Cognitive Design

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
- **API Endpoints**:
  - `/api/query` - Process user queries
  - `/api/recommend` - Get personalized recommendations
  - `/api/feedback` - Submit user feedback
  - `/api/concepts` - Get related concepts from knowledge graph

#### Cognitive Processing Layer
- **Understand Module**: NLP processing, intent extraction
- **Reason Module**: Knowledge graph querying, recommendation logic
- **Learn Module**: Feedback processing, model refinement
- **Interact Module**: Response generation, explanation creation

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

## 3. Data Flow Architecture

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

## 4. Technology Stack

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
- **spaCy**: NLP and NER
- **transformers**: BERT, Sentence-BERT models
- **sentence-transformers**: Semantic embeddings
- **NetworkX**: Knowledge graph implementation
- **scikit-learn**: ML utilities
- **numpy/pandas**: Data processing

### 4.4 Data Storage
- **JSON files**: Educational content metadata
- **Pickle files**: Trained models
- **GraphML/JSON**: Knowledge graph serialization
- **SQLite** (optional): User feedback and logs

## 5. API Design

### 5.1 Endpoints

**POST /api/query**
- Input: `{"query": "Explain quantum computing..."}`
- Output: `{"intent": "...", "entities": [...], "embedding": [...]}`

**POST /api/recommend**
- Input: `{"query_embedding": [...], "entities": [...], "user_level": "intermediate"}`
- Output: `{"learning_path": [...], "explanations": {...}}`

**POST /api/feedback**
- Input: `{"recommendation_id": "...", "rating": 5, "completed": true}`
- Output: `{"status": "success"}`

**GET /api/concepts/{concept_name}**
- Output: `{"concept": "...", "related": [...], "prerequisites": [...]}`

## 6. Security and Scalability Considerations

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

## 7. Cognitive Architecture Validation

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





