"""
Learning Service - Implements the LEARN cognitive pillar
Processes user feedback and adapts recommendations
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
from collections import defaultdict
import pickle


class LearningService:
    """Service to learn from user feedback and improve recommendations"""
    
    def __init__(self, feedback_file: Path = None):
        if feedback_file is None:
            data_dir = Path(__file__).parent.parent.parent.parent / "data"
            feedback_file = data_dir / "user_feedback.json"
        
        self.feedback_file = feedback_file
        self.feedback_file.parent.mkdir(parents=True, exist_ok=True)
        self.feedback_data = self._load_feedback()
        
        # Learning metrics
        self.concept_popularity = defaultdict(int)
        self.resource_ratings = defaultdict(list)
        self.learning_level_distribution = defaultdict(int)
        self.intent_success_rates = defaultdict(lambda: {'success': 0, 'total': 0})
        
    def _load_feedback(self) -> List[Dict[str, Any]]:
        """Load existing feedback data"""
        if self.feedback_file.exists():
            try:
                with open(self.feedback_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading feedback: {e}")
                return []
        return []
    
    def record_feedback(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """
        Record user feedback and update learning metrics
        
        Args:
            feedback: Feedback dictionary with rating, recommendation_id, etc.
            
        Returns:
            Updated feedback record
        """
        feedback_record = {
            **feedback,
            "timestamp": datetime.now().isoformat()
        }
        
        self.feedback_data.append(feedback_record)
        self._update_learning_metrics(feedback_record)
        self._save_feedback()
        
        return feedback_record
    
    def _update_learning_metrics(self, feedback: Dict[str, Any]):
        """Update internal learning metrics based on feedback"""
        # Track resource ratings
        if 'recommendation_id' in feedback and 'rating' in feedback:
            resource_id = feedback['recommendation_id']
            rating = feedback.get('rating', 0)
            self.resource_ratings[resource_id].append(rating)
        
        # Track learning level preferences
        if 'learning_level' in feedback:
            self.learning_level_distribution[feedback['learning_level']] += 1
        
        # Track concept popularity
        if 'concepts' in feedback:
            for concept in feedback['concepts']:
                self.concept_popularity[concept.lower()] += 1
        
        # Track intent success
        if 'intent' in feedback and 'rating' in feedback:
            intent = feedback['intent']
            rating = feedback['rating']
            self.intent_success_rates[intent]['total'] += 1
            if rating >= 3:  # Consider rating >= 3 as success
                self.intent_success_rates[intent]['success'] += 1
    
    def _save_feedback(self):
        """Save feedback data to file"""
        try:
            with open(self.feedback_file, 'w', encoding='utf-8') as f:
                json.dump(self.feedback_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving feedback: {e}")
    
    def get_resource_quality_score(self, resource_id: str) -> float:
        """
        Get quality score for a resource based on user feedback
        
        Args:
            resource_id: ID of the resource
            
        Returns:
            Quality score (0-5)
        """
        ratings = self.resource_ratings.get(resource_id, [])
        if not ratings:
            return 3.0  # Default neutral score
        
        return np.mean(ratings)
    
    def get_popular_concepts(self, top_k: int = 10) -> List[tuple]:
        """
        Get most popular concepts based on user interactions
        
        Args:
            top_k: Number of top concepts to return
            
        Returns:
            List of (concept, count) tuples
        """
        sorted_concepts = sorted(
            self.concept_popularity.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_concepts[:top_k]
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """
        Get insights from learning data
        
        Returns:
            Dictionary with learning insights
        """
        total_feedback = len(self.feedback_data)
        
        # Calculate average ratings
        all_ratings = []
        for ratings_list in self.resource_ratings.values():
            all_ratings.extend(ratings_list)
        avg_rating = np.mean(all_ratings) if all_ratings else 0
        
        # Calculate intent success rates
        intent_rates = {}
        for intent, stats in self.intent_success_rates.items():
            if stats['total'] > 0:
                intent_rates[intent] = stats['success'] / stats['total']
        
        # Most popular learning level
        popular_level = max(
            self.learning_level_distribution.items(),
            key=lambda x: x[1],
            default=('intermediate', 0)
        )[0]
        
        return {
            "total_feedback_count": total_feedback,
            "average_rating": float(avg_rating),
            "intent_success_rates": intent_rates,
            "popular_learning_level": popular_level,
            "learning_level_distribution": dict(self.learning_level_distribution),
            "top_concepts": [concept for concept, _ in self.get_popular_concepts(5)]
        }
    
    def adjust_recommendation_scores(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Adjust recommendation scores based on learned preferences
        
        Args:
            recommendations: List of recommendation dictionaries
            
        Returns:
            Recommendations with adjusted scores
        """
        adjusted = []
        
        for rec in recommendations:
            rec_id = rec.get('id', '')
            quality_score = self.get_resource_quality_score(rec_id)
            
            # Boost score for highly-rated resources
            if quality_score >= 4.0:
                rec['relevance_score'] = rec.get('relevance_score', 0) * 1.2
            elif quality_score >= 3.5:
                rec['relevance_score'] = rec.get('relevance_score', 0) * 1.1
            
            # Add quality score to recommendation
            rec['quality_score'] = float(quality_score)
            rec['feedback_count'] = len(self.resource_ratings.get(rec_id, []))
            
            adjusted.append(rec)
        
        # Re-sort by adjusted scores
        adjusted.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return adjusted
    
    def get_user_preferences(self, user_id: str = None) -> Dict[str, Any]:
        """
        Get learned user preferences (can be extended for multi-user)
        
        Args:
            user_id: Optional user identifier
            
        Returns:
            User preference dictionary
        """
        # For now, return global preferences
        # Can be extended to track per-user preferences
        return {
            "preferred_learning_level": max(
                self.learning_level_distribution.items(),
                key=lambda x: x[1],
                default=('intermediate', 0)
            )[0],
            "popular_concepts": [concept for concept, _ in self.get_popular_concepts(5)],
            "average_rating_threshold": 3.5
        }





















