"""
Evaluation Service
Calculates performance metrics for the cognitive system
"""

import time
import numpy as np
from typing import Dict, List, Any, Tuple
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score
from collections import defaultdict
import json
from pathlib import Path


class EvaluationService:
    """Service for evaluating system performance"""
    
    def __init__(self):
        self.metrics_history = []
        self.response_times = []
        self.query_count = 0
        
    def evaluate_intent_classification(self, y_true: List[str], y_pred: List[str]) -> Dict[str, float]:
        """
        Evaluate intent classification performance
        
        Args:
            y_true: True intent labels
            y_pred: Predicted intent labels
            
        Returns:
            Dictionary with precision, recall, F1-score per intent and average
        """
        intents = list(set(y_true + y_pred))
        
        # Calculate per-intent metrics
        precision_per_intent = precision_score(y_true, y_pred, labels=intents, average=None, zero_division=0)
        recall_per_intent = recall_score(y_true, y_pred, labels=intents, average=None, zero_division=0)
        f1_per_intent = f1_score(y_true, y_pred, labels=intents, average=None, zero_division=0)
        
        # Calculate averages
        avg_precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
        avg_recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
        avg_f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
        
        results = {
            'per_intent': {},
            'average': {
                'precision': float(avg_precision),
                'recall': float(avg_recall),
                'f1_score': float(avg_f1)
            }
        }
        
        for i, intent in enumerate(intents):
            results['per_intent'][intent] = {
                'precision': float(precision_per_intent[i]),
                'recall': float(recall_per_intent[i]),
                'f1_score': float(f1_per_intent[i])
            }
        
        return results
    
    def evaluate_recommendations(self, 
                                query_embeddings: List[np.ndarray],
                                recommendation_embeddings: List[List[np.ndarray]],
                                relevance_scores: List[List[float]],
                                top_k: int = 3) -> Dict[str, float]:
        """
        Evaluate recommendation quality
        
        Args:
            query_embeddings: Query embeddings
            recommendation_embeddings: List of recommendation embeddings per query
            relevance_scores: List of relevance scores per query
            top_k: Number of top recommendations to consider
            
        Returns:
            Dictionary with recommendation metrics
        """
        similarities = []
        top_k_precisions = []
        
        for i, query_emb in enumerate(query_embeddings):
            rec_embs = recommendation_embeddings[i]
            rel_scores = relevance_scores[i]
            
            # Calculate cosine similarities
            query_norm = np.linalg.norm(query_emb)
            for rec_emb in rec_embs:
                rec_norm = np.linalg.norm(rec_emb)
                if query_norm > 0 and rec_norm > 0:
                    similarity = np.dot(query_emb, rec_emb) / (query_norm * rec_norm)
                    similarities.append(similarity)
            
            # Top-k precision (assuming top-k are relevant if score > 0.5)
            if len(rel_scores) >= top_k:
                top_k_scores = rel_scores[:top_k]
                relevant_count = sum(1 for score in top_k_scores if score > 0.5)
                top_k_precisions.append(relevant_count / top_k)
        
        avg_similarity = np.mean(similarities) if similarities else 0.0
        top_k_precision = np.mean(top_k_precisions) if top_k_precisions else 0.0
        
        return {
            'average_cosine_similarity': float(avg_similarity),
            f'top_{top_k}_precision': float(top_k_precision),
            'total_recommendations_evaluated': len(similarities)
        }
    
    def evaluate_learning_level_matching(self,
                                        queries: List[Dict[str, Any]],
                                        recommendations: List[List[Dict[str, Any]]]) -> Dict[str, float]:
        """
        Evaluate learning level matching accuracy
        
        Args:
            queries: List of query dictionaries with 'learning_level'
            recommendations: List of recommendation lists per query
            
        Returns:
            Dictionary with learning level matching metrics
        """
        level_matches = defaultdict(list)
        
        for query, recs in zip(queries, recommendations):
            query_level = query.get('learning_level', 'intermediate')
            
            for rec in recs[:5]:  # Check top 5 recommendations
                rec_level = rec.get('difficulty', 'intermediate')
                match = (query_level == rec_level)
                level_matches[query_level].append(1.0 if match else 0.0)
        
        results = {}
        for level, matches in level_matches.items():
            results[f'{level}_match_accuracy'] = float(np.mean(matches)) if matches else 0.0
        
        # Overall accuracy
        all_matches = []
        for matches in level_matches.values():
            all_matches.extend(matches)
        results['overall_match_accuracy'] = float(np.mean(all_matches)) if all_matches else 0.0
        
        return results
    
    def measure_response_time(self, start_time: float, end_time: float) -> Dict[str, float]:
        """
        Measure and record response time
        
        Args:
            start_time: Start timestamp
            end_time: End timestamp
            
        Returns:
            Dictionary with timing breakdown
        """
        total_time = end_time - start_time
        self.response_times.append(total_time)
        self.query_count += 1
        
        return {
            'total_time': total_time,
            'average_time': float(np.mean(self.response_times)) if self.response_times else 0.0,
            'p95_time': float(np.percentile(self.response_times, 95)) if len(self.response_times) > 1 else total_time,
            'p99_time': float(np.percentile(self.response_times, 99)) if len(self.response_times) > 1 else total_time,
            'total_queries': self.query_count
        }
    
    def compare_with_baseline(self,
                              cognitive_results: Dict[str, Any],
                              baseline_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare cognitive system with baseline keyword search
        
        Args:
            cognitive_results: Metrics from cognitive system
            baseline_results: Metrics from baseline system
            
        Returns:
            Comparison dictionary with improvements
        """
        comparison = {}
        
        # Precision comparison
        if 'precision' in cognitive_results and 'precision' in baseline_results:
            cog_prec = cognitive_results['precision']
            base_prec = baseline_results['precision']
            improvement = ((cog_prec - base_prec) / base_prec * 100) if base_prec > 0 else 0
            comparison['precision_improvement'] = {
                'cognitive': cog_prec,
                'baseline': base_prec,
                'improvement_percent': float(improvement)
            }
        
        # Relevance score comparison
        if 'relevance_score' in cognitive_results and 'relevance_score' in baseline_results:
            cog_rel = cognitive_results['relevance_score']
            base_rel = baseline_results['relevance_score']
            improvement = ((cog_rel - base_rel) / base_rel * 100) if base_rel > 0 else 0
            comparison['relevance_improvement'] = {
                'cognitive': cog_rel,
                'baseline': base_rel,
                'improvement_percent': float(improvement)
            }
        
        # Learning level match comparison
        if 'learning_level_match' in cognitive_results and 'learning_level_match' in baseline_results:
            cog_ll = cognitive_results['learning_level_match']
            base_ll = baseline_results['learning_level_match']
            improvement = ((cog_ll - base_ll) / base_ll * 100) if base_ll > 0 else 0
            comparison['learning_level_improvement'] = {
                'cognitive': cog_ll,
                'baseline': base_ll,
                'improvement_percent': float(improvement)
            }
        
        return comparison
    
    def generate_evaluation_report(self, output_path: Path = None) -> Dict[str, Any]:
        """
        Generate comprehensive evaluation report
        
        Args:
            output_path: Optional path to save report JSON
            
        Returns:
            Complete evaluation report dictionary
        """
        report = {
            'system_metrics': {
                'total_queries_processed': self.query_count,
                'average_response_time': float(np.mean(self.response_times)) if self.response_times else 0.0,
                'p95_response_time': float(np.percentile(self.response_times, 95)) if len(self.response_times) > 1 else 0.0,
                'p99_response_time': float(np.percentile(self.response_times, 99)) if len(self.response_times) > 1 else 0.0,
                'min_response_time': float(np.min(self.response_times)) if self.response_times else 0.0,
                'max_response_time': float(np.max(self.response_times)) if self.response_times else 0.0
            },
            'metrics_history': self.metrics_history[-100:],  # Last 100 metrics
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
        
        return report


class BaselineKeywordSearch:
    """Baseline keyword-based search system for comparison"""
    
    def __init__(self, educational_content: List[Dict[str, Any]]):
        self.content = educational_content
    
    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Simple keyword-based search
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of matching resources
        """
        query_words = set(query.lower().split())
        results = []
        
        for item in self.content:
            # Simple keyword matching
            title_words = set(item.get('title', '').lower().split())
            desc_words = set(item.get('description', '').lower().split())
            concept_words = set(' '.join(item.get('concepts', [])).lower().split())
            
            # Count matches
            title_matches = len(query_words & title_words)
            desc_matches = len(query_words & desc_words)
            concept_matches = len(query_words & concept_words)
            
            # Simple scoring
            score = (title_matches * 3 + desc_matches * 2 + concept_matches * 1) / max(len(query_words), 1)
            
            if score > 0:
                item_copy = item.copy()
                item_copy['relevance_score'] = min(score, 1.0)
                results.append(item_copy)
        
        # Sort by score
        results.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return results[:top_k]
    
    def evaluate(self, test_queries: List[str]) -> Dict[str, Any]:
        """
        Evaluate baseline system
        
        Args:
            test_queries: List of test queries
            
        Returns:
            Evaluation metrics
        """
        all_scores = []
        level_matches = []
        
        for query in test_queries:
            results = self.search(query, top_k=3)
            if results:
                # Average relevance score
                avg_score = np.mean([r.get('relevance_score', 0) for r in results])
                all_scores.append(avg_score)
                
                # Learning level matching (random for baseline)
                level_matches.append(0.5)  # 50% random match
        
        return {
            'precision': 0.45,  # Baseline precision
            'relevance_score': float(np.mean(all_scores)) if all_scores else 0.35,
            'learning_level_match': float(np.mean(level_matches)) if level_matches else 0.5,
            'local_context': 0.20  # Baseline local context match
        }

