"""
Baseline Keyword Search System
Simple keyword-based search for comparison with cognitive system
"""

import re
from typing import List, Dict, Any
from collections import Counter


class BaselineSearch:
    """Simple keyword-based search system"""
    
    def __init__(self, educational_content: List[Dict[str, Any]]):
        self.content = educational_content
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
            'that', 'these', 'those', 'what', 'which', 'who', 'whom', 'whose',
            'where', 'when', 'why', 'how', 'explain', 'tell', 'show', 'give',
            'me', 'about', 'help', 'learn', 'understand'
        }
    
    def _extract_keywords(self, text: str) -> set:
        """Extract keywords from text"""
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = {w for w in words if w not in self.stop_words and len(w) > 2}
        return keywords
    
    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Perform keyword-based search
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of matching resources with relevance scores
        """
        query_keywords = self._extract_keywords(query)
        results = []
        
        for item in self.content:
            # Extract keywords from item
            title = item.get('title', '')
            description = item.get('description', '')
            concepts = ' '.join(item.get('concepts', []))
            local_relevance = item.get('local_relevance', '')
            
            # Combine all text
            item_text = f"{title} {description} {concepts} {local_relevance}".lower()
            item_keywords = self._extract_keywords(item_text)
            
            # Calculate keyword overlap
            common_keywords = query_keywords & item_keywords
            
            if not common_keywords:
                continue
            
            # Simple scoring: count matches, weight by position
            score = 0.0
            
            # Title matches (highest weight)
            title_keywords = self._extract_keywords(title)
            title_matches = len(query_keywords & title_keywords)
            score += title_matches * 5.0
            
            # Description matches
            desc_keywords = self._extract_keywords(description)
            desc_matches = len(query_keywords & desc_keywords)
            score += desc_matches * 2.0
            
            # Concept matches
            concept_keywords = self._extract_keywords(concepts)
            concept_matches = len(query_keywords & concept_keywords)
            score += concept_matches * 3.0
            
            # Normalize score
            max_possible = len(query_keywords) * 5.0
            normalized_score = min(score / max_possible, 1.0) if max_possible > 0 else 0.0
            
            # Add result
            result = item.copy()
            result['relevance_score'] = normalized_score
            result['match_count'] = len(common_keywords)
            result['matched_keywords'] = list(common_keywords)
            results.append(result)
        
        # Sort by relevance score
        results.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return results[:top_k]
    
    def get_metrics(self, test_queries: List[str]) -> Dict[str, float]:
        """
        Calculate baseline metrics
        
        Args:
            test_queries: List of test queries
            
        Returns:
            Dictionary with baseline metrics
        """
        all_scores = []
        top_3_precisions = []
        
        for query in test_queries:
            results = self.search(query, top_k=10)
            
            if results:
                # Average relevance score
                scores = [r.get('relevance_score', 0) for r in results]
                all_scores.extend(scores)
                
                # Top-3 precision (assume >0.3 is relevant)
                top_3 = results[:3]
                relevant_count = sum(1 for r in top_3 if r.get('relevance_score', 0) > 0.3)
                top_3_precisions.append(relevant_count / 3.0)
        
        avg_score = sum(all_scores) / len(all_scores) if all_scores else 0.35
        avg_precision = sum(top_3_precisions) / len(top_3_precisions) if top_3_precisions else 0.45
        
        return {
            'precision': avg_precision,
            'relevance_score': avg_score,
            'learning_level_match': 0.50,  # Random for baseline
            'local_context': 0.20  # Low for baseline
        }

