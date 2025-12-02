"""
Flask Backend API for Elimu Hub
Implements the cognitive processing pipeline and API endpoints
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import numpy as np
from pathlib import Path
import pickle
import joblib
from typing import Dict, List, Any
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from services.understanding_engine import IntentClassifier, EntityExtractor
from services.reasoning_engine import ReasoningEngine
from services.knowledge_graph import KnowledgeGraph
from services.learning_service import LearningService
from services.auth_service import (
    register_user,
    verify_user,
    generate_token,
    decode_token,
    verify_token,
    generate_refresh_token,
    revoke_refresh_token,
    verify_refresh_token,
    validate_username,
    validate_password
)
from services.auth_service import JWT_REFRESH_EXP_SECONDS
from functools import wraps


def require_auth(f):
    """Decorator to require valid authentication token"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        if auth_header:
            try:
                token = auth_header.split(' ')[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Invalid authorization header'}), 401
        
        if not token:
            return jsonify({'error': 'Authentication required'}), 401
        
        user = verify_token(token)
        if not user:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Add user to request context
        request.current_user = user
        return f(*args, **kwargs)
    return decorated_function

app = Flask(__name__)
CORS(app, supports_credentials=True)  # Enable CORS for React frontend and cookies

# Initialize cognitive components
print("Initializing cognitive components...")

# Load data and models
data_dir = Path(__file__).parent.parent.parent / "data"
models_dir = Path(__file__).parent.parent.parent / "models"

# Load educational content
with open(data_dir / "educational_content.json", 'r', encoding='utf-8') as f:
    educational_content = json.load(f)

# Initialize knowledge graph
kg = KnowledgeGraph()
kg.build_from_content(educational_content)

# Initialize understanding engine
try:
    with open(models_dir / "understanding_engine.pkl", 'rb') as f:
        understanding_data = pickle.load(f)
    understanding_engine = understanding_data.get('intent_classifier')
    entity_extractor = understanding_data.get('entity_extractor')
    content_embeddings = understanding_data.get('content_embeddings')
except FileNotFoundError:
    print("Warning: Understanding engine not found. Initializing on-the-fly...")
    # Initialize on-the-fly
    understanding_engine = IntentClassifier()
    
    # Extract concepts from content
    academic_concepts = set()
    for item in educational_content:
        concepts = item.get('concepts', [])
        topic = item.get('topic', '')
        if topic:
            academic_concepts.add(topic.lower())
        for concept in concepts:
            academic_concepts.add(concept.lower())
        for prereq in item.get('prerequisites', []):
            academic_concepts.add(prereq.lower())
    
    entity_extractor = EntityExtractor(academic_concepts)
    content_embeddings = None
    print("Understanding engine initialized on-the-fly")

# Initialize reasoning engine
reasoning_engine = ReasoningEngine(
    educational_content,
    kg,
    content_embeddings if content_embeddings is not None else None
)

# Initialize learning service
learning_service = LearningService()

print("Cognitive components initialized!")


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "message": "Elimu Hub API is running"
    })


@app.route('/api/query', methods=['POST'])
def process_query():
    """
    Process user query through understanding pipeline
    """
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        # Use understanding engine if available
        if understanding_engine and entity_extractor:
            from services.semantic_engine import SemanticEngine
            semantic_engine = SemanticEngine()
            
            # Intent classification
            intent_result = understanding_engine.predict(query)
            
            # Entity extraction
            entities = entity_extractor.extract_entities(query)
            
            # Semantic embedding
            query_embedding = semantic_engine.embed_query(query)
            
            result = {
                "query": query,
                "intent": intent_result["intent"],
                "intent_confidence": float(intent_result["confidence"]),
                "concepts": entities["concepts"],
                "key_words": entities.get("key_words", []),  # Major words identified
                "requires_local_context": entities["requires_local_context"],
                "learning_level": entities["learning_level"],
                "embedding": query_embedding.tolist() if isinstance(query_embedding, np.ndarray) else query_embedding,
                "noun_phrases": entities.get("noun_phrases", []),
                "named_entities": entities.get("named_entities", [])
            }
        else:
            # Fallback: simple processing
            result = {
                "query": query,
                "intent": "learn",
                "intent_confidence": 0.5,
                "concepts": [],
                "requires_local_context": "uganda" in query.lower() or "local" in query.lower(),
                "learning_level": "intermediate",
                "embedding": [],
                "noun_phrases": [],
                "named_entities": []
            }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/recommend', methods=['POST'])
def get_recommendations():
    """
    Get personalized learning recommendations based on query
    """
    try:
        data = request.get_json()
        query = data.get('query', '')
        query_embedding = data.get('embedding', [])
        concepts = data.get('concepts', [])
        requires_local_context = data.get('requires_local_context', False)
        learning_level = data.get('learning_level', 'intermediate')
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        # Get recommendations from reasoning engine (with filtering and sorting)
        recommendations = reasoning_engine.recommend(
            query=query,
            query_embedding=np.array(query_embedding) if query_embedding else None,
            concepts=concepts,
            requires_local_context=requires_local_context,
            learning_level=learning_level,
            top_k=10,  # Get more results for better filtering
            min_relevance=0.3  # Filter out low-relevance items
        )
        
        # Apply learning-based adjustments (LEARN pillar)
        recommendations = learning_service.adjust_recommendation_scores(recommendations)
        
        # Re-sort after learning adjustments (maintain relevance order)
        recommendations.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        # Limit to top results after sorting
        recommendations = recommendations[:10]
        
        # Build learning path
        learning_path = reasoning_engine.build_learning_path(
            recommendations,
            learning_level=learning_level
        )
        
        # Generate explanation
        explanation = reasoning_engine.generate_explanation(
            query,
            recommendations,
            learning_path
        )
        
        result = {
            "query": query,
            "recommendations": recommendations,
            "learning_path": learning_path,
            "explanation": explanation,
            "total_results": len(recommendations)
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/concepts/<concept_name>', methods=['GET'])
def get_concept_info(concept_name):
    """
    Get information about a specific concept from knowledge graph
    """
    try:
        concept_info = kg.get_concept_info(concept_name.lower())
        
        if not concept_info:
            return jsonify({"error": f"Concept '{concept_name}' not found"}), 404
        
        return jsonify(concept_info)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """
    Submit user feedback for learning module (LEARN pillar)
    """
    try:
        # Require authenticated user
        auth_header = request.headers.get('Authorization', '')
        token = None
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1]
        if not token:
            return jsonify({'error': 'Authorization token required'}), 401

        try:
            user_payload = decode_token(token)
            username = user_payload.get('sub')
        except Exception as e:
            return jsonify({'error': 'Invalid or expired token'}), 401

        data = request.get_json()
        recommendation_id = data.get('recommendation_id')
        rating = data.get('rating', 0)
        completed = data.get('completed', False)
        feedback_text = data.get('feedback', '')
        concepts = data.get('concepts', [])
        intent = data.get('intent', '')
        learning_level = data.get('learning_level', 'intermediate')
        
        # Record feedback using learning service
        feedback_data = {
            "recommendation_id": recommendation_id,
            "rating": rating,
            "completed": completed,
            "feedback": feedback_text,
            "concepts": concepts,
            "intent": intent,
            "learning_level": learning_level
        }
        
        feedback_record = learning_service.record_feedback({**feedback_data, 'username': username})
        
        return jsonify({
            "status": "success",
            "message": "Feedback recorded and learning system updated",
            "feedback_id": len(learning_service.feedback_data)
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route('/api/auth/register', methods=['POST'])
def auth_register():
    try:
        data = request.get_json() or {}
        username = data.get('username', '').strip() if data.get('username') else ''
        password = data.get('password', '')

        # Validate inputs
        username_valid, username_error = validate_username(username)
        if not username_valid:
            return jsonify({'error': username_error}), 400

        password_valid, password_error = validate_password(password)
        if not password_valid:
            return jsonify({'error': password_error}), 400

        try:
            user = register_user(username, password)
            return jsonify({'status': 'success', 'username': user.get('username')}), 201
        except ValueError as ve:
            return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': 'Registration failed. Please try again.'}), 500


@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    try:
        data = request.get_json() or {}
        username = data.get('username', '').strip() if data.get('username') else ''
        password = data.get('password', '')

        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400

        user = verify_user(username, password)
        if not user:
            return jsonify({'error': 'Invalid username or password'}), 401

        # Ensure user has username
        if not user.get('username'):
            import traceback
            print(f"Error: User object missing username: {user}")
            print(traceback.format_exc())
            return jsonify({'error': 'Invalid user data'}), 500

        try:
            token = generate_token(user)
        except Exception as e:
            import traceback
            print(f"Error generating token: {e}")
            print(traceback.format_exc())
            return jsonify({'error': 'Failed to generate access token'}), 500

        try:
            refresh = generate_refresh_token(user)
        except Exception as e:
            import traceback
            print(f"Error generating refresh token: {e}")
            print(traceback.format_exc())
            return jsonify({'error': 'Failed to generate refresh token'}), 500

        # set refresh token as HttpOnly cookie (secure=False for localhost/dev)
        resp = jsonify({'status': 'success', 'token': token, 'username': user.get('username')})
        resp.set_cookie('refresh_token', refresh, httponly=True, samesite='Lax', secure=False, max_age=JWT_REFRESH_EXP_SECONDS)
        return resp, 200
    except Exception as e:
        import traceback
        print(f"Error in auth_login: {e}")
        print(traceback.format_exc())
        return jsonify({'error': 'Login failed. Please try again.'}), 500



@app.route('/api/auth/refresh', methods=['POST'])
def auth_refresh():
    try:
        # If client didn't send refresh token in JSON, check cookie
        data = request.get_json() or {}
        refresh_token = data.get('refresh_token') or request.cookies.get('refresh_token')
        if not refresh_token:
            return jsonify({'error': 'refresh_token required'}), 400

        valid_user = verify_refresh_token(refresh_token)
        if not valid_user:
            return jsonify({'error': 'invalid refresh token'}), 401

        # Ensure user has username
        if not valid_user.get('username'):
            import traceback
            print(f"Error: User object missing username in refresh: {valid_user}")
            print(traceback.format_exc())
            return jsonify({'error': 'Invalid user data'}), 500

        # rotate refresh token: revoke old and issue new
        try:
            revoke_refresh_token(refresh_token)
        except Exception as e:
            print(f"Warning: Could not revoke old refresh token: {e}")
        
        try:
            new_refresh = generate_refresh_token(valid_user)
        except Exception as e:
            import traceback
            print(f"Error generating refresh token: {e}")
            print(traceback.format_exc())
            return jsonify({'error': 'Failed to generate refresh token'}), 500

        # issue a fresh access token
        try:
            new_token = generate_token(valid_user)
        except Exception as e:
            import traceback
            print(f"Error generating access token: {e}")
            print(traceback.format_exc())
            return jsonify({'error': 'Failed to generate access token'}), 500
        
        resp = jsonify({'status': 'success', 'token': new_token})
        resp.set_cookie('refresh_token', new_refresh, httponly=True, samesite='Lax', secure=False, max_age=JWT_REFRESH_EXP_SECONDS)
        return resp, 200
    except Exception as e:
        import traceback
        print(f"Error in auth_refresh: {e}")
        print(traceback.format_exc())
        return jsonify({'error': 'Internal server error during token refresh'}), 500


@app.route('/api/auth/logout', methods=['POST'])
def auth_logout():
    try:
        # accept token from JSON or cookie
        data = request.get_json() or {}
        refresh_token = data.get('refresh_token') or request.cookies.get('refresh_token')
        if not refresh_token:
            return jsonify({'error': 'refresh_token required'}), 400

        revoke_refresh_token(refresh_token)
        resp = jsonify({'status': 'success'})
        # unset cookie
        resp.set_cookie('refresh_token', '', expires=0)
        return resp, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/quizzes/<quiz_id>', methods=['GET'])
def get_quiz(quiz_id):
    """Return a small sample quiz for testing. In real deployment this would fetch from DB."""
    # Example quiz content (static for demo)
    sample_quiz = {
        'id': 'quiz-ml-basics',
        'title': 'Intro to Machine Learning - Quick Quiz',
        'questions': [
            {
                'id': 'q1',
                'question': 'What is supervised learning?',
                'choices': [
                    'Learning without any labels',
                    'Learning from labeled examples',
                    'Clustering data points',
                    'Reinforcement learning'
                ],
                'answer_index': 1
            },
            {
                'id': 'q2',
                'question': 'Which algorithm is used for classification?',
                'choices': ['KMeans', 'Linear Regression', 'Logistic Regression', 'PCA'],
                'answer_index': 2
            }
        ]
    }

    # attempt to load persistent quizzes list from repo data/quizzes.json
    quizzes_file = Path(__file__).parent.parent.parent / 'data' / 'quizzes.json'
    if quizzes_file.exists():
        try:
            with open(quizzes_file, 'r', encoding='utf-8') as f:
                quizzes = json.load(f)
            for q in quizzes:
                if q.get('id') == quiz_id:
                    return jsonify(q)
        except Exception:
            pass

    # fallback to built-in sample
    if quiz_id == sample_quiz['id'] or quiz_id == 'sample':
        return jsonify(sample_quiz)

    return jsonify({'error': 'Quiz not found'}), 404



@app.route('/api/quizzes', methods=['GET'])
def list_quizzes():
    quizzes_file = Path(__file__).parent.parent.parent / 'data' / 'quizzes.json'
    if quizzes_file.exists():
        try:
            with open(quizzes_file, 'r', encoding='utf-8') as f:
                quizzes = json.load(f)
            # return lightweight list
            return jsonify([{'id': q.get('id'), 'title': q.get('title'), 'description': q.get('description')} for q in quizzes])
        except Exception:
            pass
    # fallback
    return jsonify([{'id': sample_quiz.get('id'), 'title': sample_quiz.get('title'), 'description': sample_quiz.get('title')}])


@app.route('/api/quizzes', methods=['POST'])
def create_quiz():
    # require auth
    auth_header = request.headers.get('Authorization', '')
    token = None
    if auth_header.startswith('Bearer '):
        token = auth_header.split(' ', 1)[1]
    if not token:
        return jsonify({'error': 'Authorization token required'}), 401
    try:
        user_payload = decode_token(token)
    except Exception:
        return jsonify({'error': 'Invalid token'}), 401

    try:
        data = request.get_json() or {}
        qid = data.get('id')
        if not qid:
            return jsonify({'error': 'id is required'}), 400
        quizzes_file = Path(__file__).parent.parent.parent / 'data' / 'quizzes.json'
        quizzes = []
        if quizzes_file.exists():
            with open(quizzes_file, 'r', encoding='utf-8') as f:
                quizzes = json.load(f)

        # prevent duplicates
        if any(q.get('id') == qid for q in quizzes):
            return jsonify({'error': 'quiz id exists'}), 400

        quizzes.append(data)
        with open(quizzes_file, 'w', encoding='utf-8') as f:
            json.dump(quizzes, f, indent=2)

        return jsonify({'status': 'created', 'id': qid}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/quizzes/<quiz_id>', methods=['PUT'])
def update_quiz(quiz_id):
    # require auth
    auth_header = request.headers.get('Authorization', '')
    token = None
    if auth_header.startswith('Bearer '):
        token = auth_header.split(' ', 1)[1]
    if not token:
        return jsonify({'error': 'Authorization token required'}), 401
    try:
        user_payload = decode_token(token)
    except Exception:
        return jsonify({'error': 'Invalid token'}), 401

    try:
        data = request.get_json() or {}
        quizzes_file = Path(__file__).parent.parent.parent / 'data' / 'quizzes.json'
        quizzes = []
        if quizzes_file.exists():
            with open(quizzes_file, 'r', encoding='utf-8') as f:
                quizzes = json.load(f)

        updated = False
        for idx, q in enumerate(quizzes):
            if q.get('id') == quiz_id:
                quizzes[idx] = {**q, **data}
                updated = True
                break

        if not updated:
            return jsonify({'error': 'Quiz not found'}), 404

        with open(quizzes_file, 'w', encoding='utf-8') as f:
            json.dump(quizzes, f, indent=2)

        return jsonify({'status': 'updated', 'id': quiz_id}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/quizzes/<quiz_id>', methods=['DELETE'])
def delete_quiz(quiz_id):
    # require auth
    auth_header = request.headers.get('Authorization', '')
    token = None
    if auth_header.startswith('Bearer '):
        token = auth_header.split(' ', 1)[1]
    if not token:
        return jsonify({'error': 'Authorization token required'}), 401
    try:
        user_payload = decode_token(token)
    except Exception:
        return jsonify({'error': 'Invalid token'}), 401

    try:
        quizzes_file = Path(__file__).parent.parent.parent / 'data' / 'quizzes.json'
        if not quizzes_file.exists():
            return jsonify({'error': 'No quizzes available'}), 404

        with open(quizzes_file, 'r', encoding='utf-8') as f:
            quizzes = json.load(f)

        new_quizzes = [q for q in quizzes if q.get('id') != quiz_id]
        if len(new_quizzes) == len(quizzes):
            return jsonify({'error': 'Quiz not found'}), 404

        with open(quizzes_file, 'w', encoding='utf-8') as f:
            json.dump(new_quizzes, f, indent=2)

        return jsonify({'status': 'deleted', 'id': quiz_id}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/me', methods=['GET'])
@require_auth
def get_profile():
    """Get current user profile - requires authentication"""
    user = getattr(request, 'current_user', None)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    username = user.get('username')
    return jsonify({
        'username': username,
        'profile': {
            'username': username,
            'created_at': user.get('created_at')
        }
    }), 200


@app.route('/api/learning/insights', methods=['GET'])
def get_learning_insights():
    """
    Get insights from the learning system (LEARN pillar)
    """
    try:
        insights = learning_service.get_learning_insights()
        return jsonify(insights)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/answer', methods=['POST'])
def get_direct_answer():
    """
    Get direct answers to the exact question from knowledge sources
    Identifies key words and fetches content from various sources
    All answers are filtered and sorted by relevance
    """
    try:
        from services.query_answering import QueryAnsweringService
        
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        # Initialize query answering service
        qa_service = QueryAnsweringService()
        
        # Get direct answers (already filtered and sorted by relevance)
        answer_result = qa_service.answer_question(query)
        
        # Ensure answers are sorted by relevance (highest first)
        if answer_result.get('answers'):
            answer_result['answers'].sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return jsonify(answer_result)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/all-solutions', methods=['POST'])
def get_all_solutions():
    """
    Get all solutions (recommendations + direct answers) filtered and sorted by relevance
    """
    try:
        from services.query_answering import QueryAnsweringService
        
        data = request.get_json()
        query = data.get('query', '')
        query_embedding = data.get('embedding', [])
        concepts = data.get('concepts', [])
        requires_local_context = data.get('requires_local_context', False)
        learning_level = data.get('learning_level', 'intermediate')
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        # Get recommendations (already filtered and sorted)
        recommendations = reasoning_engine.recommend(
            query=query,
            query_embedding=np.array(query_embedding) if query_embedding else None,
            concepts=concepts,
            requires_local_context=requires_local_context,
            learning_level=learning_level,
            top_k=15,
            min_relevance=0.3
        )
        
        # Apply learning adjustments
        recommendations = learning_service.adjust_recommendation_scores(recommendations)
        recommendations.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        # Get direct answers (already filtered and sorted)
        qa_service = QueryAnsweringService()
        answer_result = qa_service.answer_question(query)
        direct_answers = answer_result.get('answers', [])
        
        # Combine and normalize all solutions
        all_solutions = []
        
        # Add recommendations with type indicator
        for rec in recommendations:
            all_solutions.append({
                **rec,
                'solution_type': 'recommendation',
                'display_order': rec.get('relevance_score', 0)
            })
        
        # Add direct answers with type indicator
        for answer in direct_answers:
            all_solutions.append({
                'id': f"answer_{answer.get('source', 'unknown').lower().replace(' ', '_')}",
                'title': answer.get('title', ''),
                'type': 'article',
                'topic': query,
                'difficulty': learning_level,
                'description': answer.get('summary', ''),
                'url': answer.get('url', ''),
                'source': answer.get('source', ''),
                'concepts': [],
                'local_relevance': '',
                'relevance_score': answer.get('relevance_score', 0),
                'solution_type': 'direct_answer',
                'display_order': answer.get('relevance_score', 0)
            })
        
        # Final sort by relevance score (highest first)
        all_solutions.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        # Filter out very low relevance items
        filtered_solutions = [s for s in all_solutions if s.get('relevance_score', 0) >= 0.25]
        
        return jsonify({
            'query': query,
            'total_solutions': len(filtered_solutions),
            'solutions': filtered_solutions,
            'key_words': answer_result.get('key_words', []),
            'technical_terms': answer_result.get('technical_terms', [])
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/data/enrich', methods=['POST'])
def enrich_data():
    """
    Enrich educational content from open sources
    """
    try:
        from services.data_enrichment import DataEnrichmentService
        
        # Require authenticated user to enrich dataset
        auth_header = request.headers.get('Authorization', '')
        token = None
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1]
        if not token:
            return jsonify({'error': 'Authorization token required'}), 401
        try:
            user_payload = decode_token(token)
            username = user_payload.get('sub')
        except Exception:
            return jsonify({'error': 'Invalid or expired token'}), 401

        data = request.get_json() or {}
        topics = data.get('topics', [])
        
        if not topics:
            # Default topics if none provided
            topics = [
                'quantum computing',
                'machine learning',
                'artificial intelligence',
                'blockchain',
                'data science'
            ]
        
        service = DataEnrichmentService()
        new_content = service.fetch_educational_topics(topics)
        
        # Load existing content
        with open(data_dir / "educational_content.json", 'r', encoding='utf-8') as f:
            existing_content = json.load(f)
        
        # Merge content
        enriched_content = service.merge_with_existing_content(existing_content, new_content)
        
        # Save enriched content
        with open(data_dir / "educational_content.json", 'w', encoding='utf-8') as f:
            json.dump(enriched_content, f, indent=2, ensure_ascii=False)
        
        return jsonify({
            "status": "success",
            "message": f"Enriched dataset with {len(new_content)} new resources",
            "total_resources": len(enriched_content),
            "new_resources": len(new_content)
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

