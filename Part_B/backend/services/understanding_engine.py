"""
Understanding Engine Service
Implements intent classification and entity extraction
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from typing import Dict, Any
import joblib


class IntentClassifier:
    """Classify user query intent."""
    
    def __init__(self):
        self.intents = [
            "explain",
            "recommend",
            "compare",
            "apply",
            "learn"
        ]
        
        self.training_data = {
            "explain": [
                "explain quantum computing",
                "what is machine learning",
                "tell me about blockchain",
                "how does neural network work",
                "explain the basics of"
            ],
            "recommend": [
                "recommend resources for",
                "show me learning materials",
                "what should I study",
                "give me a learning path",
                "suggest courses on"
            ],
            "compare": [
                "compare quantum and classical",
                "difference between",
                "what's the difference",
                "how is X different from Y"
            ],
            "apply": [
                "how can I use",
                "applications of",
                "show me how it's used",
                "relevant to",
                "how is this used in"
            ],
            "learn": [
                "learn about",
                "teach me",
                "I want to understand",
                "help me learn"
            ]
        }
        
        self.model = None
        self._train()
    
    def _train(self):
        """Train the intent classifier."""
        X_train = []
        y_train = []
        
        for intent, examples in self.training_data.items():
            for example in examples:
                X_train.append(example)
                y_train.append(intent)
        
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, ngram_range=(1, 2))),
            ('clf', MultinomialNB())
        ])
        
        self.model.fit(X_train, y_train)
    
    def predict(self, query: str) -> Dict[str, Any]:
        """Predict intent for a query."""
        intent = self.model.predict([query])[0]
        probabilities = self.model.predict_proba([query])[0]
        intent_probs = dict(zip(self.model.classes_, probabilities))
        
        return {
            "intent": intent,
            "confidence": float(intent_probs[intent]),
            "all_probabilities": intent_probs
        }


class EntityExtractor:
    """Extract entities and concepts from user queries."""
    
    def __init__(self, academic_concepts: set):
        self.academic_concepts = academic_concepts
        self.context_keywords = ["uganda", "local", "relevant", "applicable", "context"]
    
    def extract_entities(self, query: str) -> Dict[str, Any]:
        """Extract entities from query."""
        import re
        
        query_lower = query.lower()
        
        concepts = [
            concept for concept in self.academic_concepts 
            if concept in query_lower
        ]
        
        requires_local_context = any(
            keyword in query_lower 
            for keyword in self.context_keywords
        )
        
        learning_level = self._infer_learning_level(query)
        
        # Extract key words (major words in the question)
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
            'that', 'these', 'those', 'what', 'which', 'who', 'whom', 'whose',
            'where', 'when', 'why', 'how', 'explain', 'tell', 'show', 'give', 'me', 'about'
        }
        
        words = re.findall(r'\b\w+\b', query_lower)
        key_words = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Extract noun phrases
        noun_phrases = []
        for i in range(len(key_words) - 1):
            if key_words[i] in ['quantum', 'machine', 'artificial', 'neural', 'deep', 'blockchain', 'data']:
                noun_phrases.append(f"{key_words[i]} {key_words[i+1]}")
        
        return {
            "concepts": concepts,
            "key_words": key_words[:10],  # Top 10 key words
            "noun_phrases": noun_phrases,
            "named_entities": [],
            "requires_local_context": requires_local_context,
            "learning_level": learning_level
        }
    
    def _infer_learning_level(self, query: str) -> str:
        """Infer user's learning level from query."""
        query_lower = query.lower()
        
        beginner_keywords = ["basics", "introduction", "beginner", "explain", "what is"]
        advanced_keywords = ["advanced", "deep dive", "implementation", "algorithm", "optimize"]
        
        if any(kw in query_lower for kw in beginner_keywords):
            return "beginner"
        elif any(kw in query_lower for kw in advanced_keywords):
            return "advanced"
        else:
            return "intermediate"


# For backward compatibility
UnderstandingEngine = IntentClassifier

