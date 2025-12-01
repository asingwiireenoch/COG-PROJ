"""
Query Answering Service
Fetches direct content and answers from knowledge sources based on user questions
"""

import requests
import json
import re
from typing import Dict, List, Any, Optional
import urllib.parse
import time


class QueryAnsweringService:
    """Service to fetch direct answers from knowledge sources based on questions."""
    
    def __init__(self):
        self.request_delay = 1  # Delay between requests
    
    def extract_key_words(self, query: str) -> Dict[str, Any]:
        """
        Extract major/key words from a question.
        
        Args:
            query: User's question
            
        Returns:
            Dictionary with extracted key words, important terms, and question type
        """
        query_lower = query.lower()
        
        # Remove common stop words and question words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
            'that', 'these', 'those', 'what', 'which', 'who', 'whom', 'whose',
            'where', 'when', 'why', 'how', 'explain', 'tell', 'show', 'give',
            'me', 'about', 'is', 'are', 'does', 'do', 'can', 'could', 'would'
        }
        
        # Extract words (remove punctuation, split by spaces)
        words = re.findall(r'\b\w+\b', query_lower)
        
        # Filter out stop words and get important terms
        important_words = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Identify question type
        question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'which', 'explain', 'tell', 'show']
        question_type = 'general'
        for qw in question_words:
            if query_lower.startswith(qw):
                question_type = qw
                break
        
        # Extract noun phrases (simple pattern: adjective + noun)
        noun_phrases = []
        for i in range(len(important_words) - 1):
            # Check for common adjective + noun patterns
            if important_words[i] in ['quantum', 'machine', 'artificial', 'neural', 'deep', 'blockchain', 'data']:
                noun_phrases.append(f"{important_words[i]} {important_words[i+1]}")
        
        # Extract technical terms
        technical_terms = [
            'quantum computing', 'machine learning', 'artificial intelligence',
            'blockchain', 'neural network', 'deep learning', 'data science',
            'cybersecurity', 'cloud computing', 'internet of things', 'iot',
            'algorithm', 'optimization', 'database', 'software engineering'
        ]
        
        found_technical_terms = []
        for term in technical_terms:
            if term in query_lower:
                found_technical_terms.append(term)
        
        # Extract location/context terms
        location_terms = ['uganda', 'africa', 'local', 'regional', 'kampala', 'mukono']
        found_locations = [loc for loc in location_terms if loc in query_lower]
        
        return {
            'key_words': important_words[:10],  # Top 10 key words
            'technical_terms': found_technical_terms,
            'noun_phrases': noun_phrases,
            'locations': found_locations,
            'question_type': question_type,
            'full_query': query
        }
    
    def fetch_wikipedia_answer(self, query: str, key_words: List[str]) -> Dict[str, Any]:
        """
        Fetch direct answer from Wikipedia based on the question.
        
        Args:
            query: Original question
            key_words: Extracted key words
            
        Returns:
            Dictionary with Wikipedia content
        """
        try:
            # Use the most important technical term or first key word
            search_term = key_words[0] if key_words else query.split()[0]
            
            # Wikipedia API search
            search_api = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'list': 'search',
                'srsearch': search_term,
                'format': 'json',
                'srlimit': 1
            }
            
            response = requests.get(search_api, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            search_results = data.get('query', {}).get('search', [])
            if not search_results:
                return None
            
            # Get the first result
            title = search_results[0]['title']
            
            # Get page summary
            summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}"
            page_response = requests.get(summary_url, timeout=10)
            
            if page_response.status_code == 200:
                page_data = page_response.json()
                
                return {
                    'source': 'Wikipedia',
                    'title': page_data.get('title', title),
                    'url': page_data.get('content_urls', {}).get('desktop', {}).get('page', ''),
                    'summary': page_data.get('extract', ''),
                    'full_text': page_data.get('extract', ''),
                    'relevance_score': 0.9
                }
        except Exception as e:
            print(f"Error fetching Wikipedia answer: {e}")
            return None
    
    def calculate_answer_relevance(self, answer: Dict[str, Any], query: str, key_words: List[str]) -> float:
        """
        Calculate relevance score for an answer based on query and key words.
        
        Returns:
            Relevance score between 0 and 1
        """
        score = 0.0
        query_lower = query.lower()
        answer_title = answer.get('title', '').lower()
        answer_summary = answer.get('summary', '').lower()
        source = answer.get('source', '').lower()
        
        # 1. Key word matching in title and summary
        key_word_matches = sum(1 for kw in key_words if kw in answer_title or kw in answer_summary)
        if key_words:
            score += (key_word_matches / len(key_words)) * 0.4
        
        # 2. Query word matching
        query_words = set([w for w in query_lower.split() if len(w) > 3])
        answer_words = set((answer_title + ' ' + answer_summary).split())
        word_match_ratio = len(query_words.intersection(answer_words)) / max(len(query_words), 1)
        score += word_match_ratio * 0.3
        
        # 3. Source quality boost
        high_quality_sources = ['wikipedia', 'khan academy', 'mit']
        if any(hqs in source for hqs in high_quality_sources):
            score += 0.2
        
        # 4. Base relevance from answer (if provided)
        if 'relevance_score' in answer:
            score = max(score, answer['relevance_score'] * 0.5)
        
        return min(max(score, 0.0), 1.0)
    
    def fetch_multiple_sources(self, query: str, key_words: List[str]) -> List[Dict[str, Any]]:
        """
        Fetch answers from multiple knowledge sources, calculate relevance, and sort.
        
        Args:
            query: Original question
            key_words: Extracted key words
            
        Returns:
            List of content from various sources, sorted by relevance
        """
        answers = []
        
        # Fetch from Wikipedia
        wiki_answer = self.fetch_wikipedia_answer(query, key_words)
        if wiki_answer:
            answers.append(wiki_answer)
            time.sleep(self.request_delay)
        
        # Generate links to other sources
        search_term = ' '.join(key_words[:3]) if key_words else query
        search_encoded = urllib.parse.quote(search_term)
        
        # Khan Academy
        answers.append({
            'source': 'Khan Academy',
            'title': f'Khan Academy: {search_term.title()}',
            'url': f'https://www.khanacademy.org/search?page_search_query={search_encoded}',
            'summary': f'Educational resources on {search_term} from Khan Academy including videos, exercises, and articles.',
            'full_text': f'Search Khan Academy for comprehensive learning materials on {search_term}.',
            'relevance_score': 0.7  # Base score, will be recalculated
        })
        
        # MIT OpenCourseWare
        answers.append({
            'source': 'MIT OpenCourseWare',
            'title': f'MIT OCW: {search_term.title()}',
            'url': f'https://ocw.mit.edu/search/?q={search_encoded}',
            'summary': f'Free MIT course materials on {search_term} including lecture notes, assignments, and exams.',
            'full_text': f'Access MIT OpenCourseWare for university-level course materials on {search_term}.',
            'relevance_score': 0.7
        })
        
        # YouTube Educational
        youtube_query = urllib.parse.quote(f"{search_term} tutorial explanation")
        answers.append({
            'source': 'YouTube Educational',
            'title': f'YouTube: {search_term.title()} Tutorials',
            'url': f'https://www.youtube.com/results?search_query={youtube_query}',
            'summary': f'Video tutorials and explanations on {search_term} from educational YouTube channels.',
            'full_text': f'Watch educational videos and tutorials on {search_term} from YouTube.',
            'relevance_score': 0.65
        })
        
        # Calculate relevance for each answer
        for answer in answers:
            answer['relevance_score'] = self.calculate_answer_relevance(answer, query, key_words)
        
        # Filter by minimum relevance (0.3) and sort by relevance
        filtered_answers = [a for a in answers if a['relevance_score'] >= 0.3]
        filtered_answers.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return filtered_answers
    
    def answer_question(self, query: str) -> Dict[str, Any]:
        """
        Main method to answer a question by extracting key words and fetching content.
        
        Args:
            query: User's question
            
        Returns:
            Dictionary with key words, extracted information, and answers from sources
        """
        # Extract key words
        extraction_result = self.extract_key_words(query)
        
        # Fetch answers from multiple sources
        answers = self.fetch_multiple_sources(query, extraction_result['key_words'])
        
        return {
            'query': query,
            'key_words': extraction_result['key_words'],
            'technical_terms': extraction_result['technical_terms'],
            'noun_phrases': extraction_result['noun_phrases'],
            'locations': extraction_result['locations'],
            'question_type': extraction_result['question_type'],
            'answers': answers,
            'total_sources': len(answers)
        }

