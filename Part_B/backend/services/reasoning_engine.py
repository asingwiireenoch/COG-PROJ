"""
Reasoning Engine Service
Implements recommendation logic and learning path construction
"""

import numpy as np
from typing import Dict, List, Any, Optional
from services.knowledge_graph import KnowledgeGraph
from services.semantic_engine import SemanticEngine
import urllib.parse


class ReasoningEngine:
    """Reasoning engine for generating recommendations and learning paths."""
    
    def __init__(self, content: List[Dict[str, Any]], 
                 knowledge_graph: KnowledgeGraph,
                 content_embeddings: Optional[np.ndarray] = None):
        self.content = content
        self.kg = knowledge_graph
        self.content_embeddings = content_embeddings
        self.semantic_engine = SemanticEngine()
        
        # Note: we avoid generating large content embeddings at startup to keep
        # the application responsive. The semantic engine is lazy-loaded and
        # per-item embeddings are produced on demand when scoring.
    
    def _generate_working_url(self, item: Dict[str, Any]) -> str:
        """
        Generate a working URL for a recommendation item.
        If the item has a valid URL from a known source, use it.
        Otherwise, generate URLs to open source educational platforms.
        """
        existing_url = item.get('url', '')
        topic = item.get('topic', '')
        title = item.get('title', '')
        item_type = item.get('type', 'article')
        source = item.get('source', '')
        
        # If URL is valid and not a placeholder, use it
        if existing_url and 'example.com' not in existing_url.lower() and existing_url.startswith('http'):
            return existing_url
        
        # Generate URL based on source
        if source:
            source_lower = source.lower()
            if 'wikipedia' in source_lower:
                # Wikipedia URL
                topic_encoded = urllib.parse.quote(topic.replace(' ', '_'))
                return f"https://en.wikipedia.org/wiki/{topic_encoded}"
            elif 'khan' in source_lower:
                # Khan Academy search
                topic_encoded = urllib.parse.quote(topic)
                return f"https://www.khanacademy.org/search?page_search_query={topic_encoded}"
            elif 'mit' in source_lower or 'ocw' in source_lower:
                # MIT OpenCourseWare
                topic_encoded = urllib.parse.quote(topic)
                return f"https://ocw.mit.edu/search/?q={topic_encoded}"
            elif 'coursera' in source_lower:
                # Coursera
                topic_encoded = urllib.parse.quote(topic)
                return f"https://www.coursera.org/search?query={topic_encoded}"
            elif 'edx' in source_lower:
                # edX
                topic_encoded = urllib.parse.quote(topic)
                return f"https://www.edx.org/search?q={topic_encoded}"
            elif 'openstax' in source_lower:
                # OpenStax
                topic_encoded = urllib.parse.quote(topic)
                return f"https://openstax.org/search?q={topic_encoded}"
            elif 'youtube' in source_lower:
                # YouTube Educational
                topic_encoded = urllib.parse.quote(f"{topic} tutorial education")
                return f"https://www.youtube.com/results?search_query={topic_encoded}"
        
        # Default: Generate URLs based on topic and type
        topic_encoded = urllib.parse.quote(topic)
        
        # Priority order for URL generation
        if item_type == 'video':
            # YouTube for videos
            return f"https://www.youtube.com/results?search_query={topic_encoded}+tutorial+education"
        elif item_type == 'course':
            # Coursera for courses
            return f"https://www.coursera.org/search?query={topic_encoded}"
        elif item_type == 'textbook':
            # OpenStax for textbooks
            return f"https://openstax.org/search?q={topic_encoded}"
        else:
            # Default: Wikipedia for articles
            topic_wiki = topic.replace(' ', '_')
            return f"https://en.wikipedia.org/wiki/{topic_wiki}"
    
    def calculate_relevance_score(self, item: Dict[str, Any], query: str, 
                                  query_embedding: np.ndarray, concepts: List[str],
                                  requires_local_context: bool, learning_level: str) -> float:
        """
        Calculate comprehensive relevance score for an item based on the query.
        
        Returns:
            Relevance score between 0 and 1
        """
        score = 0.0
        query_lower = query.lower()
        item_title = item.get('title', '').lower()
        item_description = item.get('description', '').lower()
        item_topic = item.get('topic', '').lower()
        
        # 1. Semantic similarity (base score, normalized to 0-1)
        item_text = f"{item_title} {item_description} {item_topic}"
        item_embedding = self.semantic_engine.embed_query(item_text)
        semantic_sim = float(np.dot(
            query_embedding / (np.linalg.norm(query_embedding) + 1e-8),
            item_embedding / (np.linalg.norm(item_embedding) + 1e-8)
        ))
        # Normalize semantic similarity from [-1, 1] to [0, 1]
        score += (semantic_sim + 1) / 2 * 0.4  # 40% weight
        
        # 2. Keyword matching in title (high importance)
        query_words = set(query_lower.split())
        title_words = set(item_title.split())
        title_match_ratio = len(query_words.intersection(title_words)) / max(len(query_words), 1)
        score += title_match_ratio * 0.25  # 25% weight
        
        # 3. Concept matching
        item_concepts = [c.lower() for c in item.get('concepts', [])]
        concept_matches = sum(1 for c in concepts if c.lower() in item_concepts or c.lower() == item_topic)
        if concepts:
            concept_score = min(concept_matches / len(concepts), 1.0)
            score += concept_score * 0.15  # 15% weight
        
        # 4. Topic matching
        if item_topic and any(word in item_topic for word in query_words if len(word) > 3):
            score += 0.1  # 10% weight
        
        # 5. Local context boost
        if requires_local_context and item.get('local_relevance'):
            score += 0.05  # 5% weight
        
        # 6. Learning level match
        item_difficulty = item.get('difficulty', 'intermediate').lower()
        if item_difficulty == learning_level:
            score += 0.05  # 5% weight
        
        # Ensure score is between 0 and 1
        return min(max(score, 0.0), 1.0)
    
    def recommend(self, query: str, query_embedding: Optional[np.ndarray] = None,
                  concepts: List[str] = None, requires_local_context: bool = False,
                  learning_level: str = 'intermediate', top_k: int = 10,
                  min_relevance: float = 0.3) -> List[Dict[str, Any]]:
        """
        Generate personalized recommendations with filtering and sorting by relevance.
        
        Args:
            query: User's query
            query_embedding: Query embedding vector
            concepts: Extracted concepts
            requires_local_context: Whether local context is needed
            learning_level: User's learning level
            top_k: Maximum number of recommendations
            min_relevance: Minimum relevance score threshold (0-1)
        
        Returns:
            List of recommendations sorted by relevance (highest first)
        """
        if concepts is None:
            concepts = []
        
        # Generate query embedding if not provided
        if query_embedding is None:
            query_embedding = self.semantic_engine.embed_query(query)
        
        # Score each content item with comprehensive relevance calculation
        scored_items = []
        for idx, item in enumerate(self.content):
            relevance_score = self.calculate_relevance_score(
                item, query, query_embedding, concepts,
                requires_local_context, learning_level
            )
            
            scored_items.append({
                'item': item,
                'score': relevance_score,
                'index': idx
            })
        
        # Filter by minimum relevance threshold
        filtered_items = [s for s in scored_items if s['score'] >= min_relevance]
        
        # Sort by relevance score (highest first)
        filtered_items.sort(key=lambda x: x['score'], reverse=True)
        
        # Take top k
        top_items = filtered_items[:top_k]
        
        recommendations = []
        for scored in top_items:
            item = scored['item']
            
            # Ensure URL is working and valid
            working_url = self._generate_working_url(item)
            
            recommendations.append({
                'id': item.get('id'),
                'title': item.get('title'),
                'type': item.get('type'),
                'topic': item.get('topic'),
                'difficulty': item.get('difficulty'),
                'description': item.get('description'),
                'url': working_url,
                'source': item.get('source', 'Open Source'),
                'concepts': item.get('concepts', []),
                'local_relevance': item.get('local_relevance', ''),
                'relevance_score': scored['score']  # Normalized 0-1 score
            })
        
        return recommendations
    
    def build_learning_path(self, recommendations: List[Dict[str, Any]],
                           learning_level: str = 'intermediate') -> List[Dict[str, Any]]:
        """Build a structured learning path from recommendations."""
        learning_path = []
        
        # Ensure all recommendations have working URLs
        for rec in recommendations:
            if not rec.get('url') or 'example.com' in rec.get('url', '').lower():
                rec['url'] = self._generate_working_url(rec)
        
        # Group by difficulty
        beginner_items = [r for r in recommendations if r.get('difficulty') == 'beginner']
        intermediate_items = [r for r in recommendations if r.get('difficulty') == 'intermediate']
        advanced_items = [r for r in recommendations if r.get('difficulty') == 'advanced']
        
        # Sort items within each difficulty group by relevance
        beginner_items.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        intermediate_items.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        advanced_items.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        # Build path: beginner -> intermediate -> advanced
        if beginner_items:
            learning_path.append({
                'stage': 'foundation',
                'items': beginner_items[:2],  # Top 2 by relevance
                'description': 'Start with these foundational resources (sorted by relevance)'
            })
        
        if intermediate_items:
            learning_path.append({
                'stage': 'core',
                'items': intermediate_items[:2],  # Top 2 by relevance
                'description': 'Build deeper understanding with these resources (sorted by relevance)'
            })
        
        if advanced_items:
            learning_path.append({
                'stage': 'advanced',
                'items': advanced_items[:1],  # Top 1 by relevance
                'description': 'Explore advanced topics (sorted by relevance)'
            })
        
        # If no items match difficulty, use all recommendations
        if not learning_path:
            learning_path.append({
                'stage': 'recommended',
                'items': recommendations,
                'description': 'Recommended learning resources'
            })
        
        return learning_path
    
    def generate_explanation(self, query: str, recommendations: List[Dict[str, Any]],
                            learning_path: List[Dict[str, Any]]) -> str:
        """Generate natural language explanation for recommendations."""
        explanation_parts = []
        
        explanation_parts.append(f"Based on your query about '{query}', I've identified relevant learning resources.")
        
        if learning_path:
            explanation_parts.append(f"\nI've organized {len(recommendations)} resources into a structured learning path:")
            
            for stage in learning_path:
                stage_name = stage['stage'].title()
                item_count = len(stage['items'])
                explanation_parts.append(f"\n{stage_name} Stage ({item_count} resources):")
                explanation_parts.append(f"  {stage['description']}")
                
                for item in stage['items']:
                    explanation_parts.append(f"  - {item['title']} ({item['type']})")
        
        # Add local relevance note if applicable
        local_items = [r for r in recommendations if r.get('local_relevance')]
        if local_items:
            explanation_parts.append(f"\n{len(local_items)} of these resources include local Ugandan context and applications.")
        
        return "\n".join(explanation_parts)

