"""
Query Answering Service
Fetches direct content and answers from knowledge sources based on user questions
Uses web scraping to get real-time recommendations, references, and video links
"""

import requests
import json
import re
from typing import Dict, List, Any, Optional
import urllib.parse
import time
from pathlib import Path

# Try to import BeautifulSoup for web scraping
try:
    from bs4 import BeautifulSoup
    HAS_BEAUTIFULSOUP = True
except ImportError:
    HAS_BEAUTIFULSOUP = False
    print("Warning: beautifulsoup4 not installed. Some features may be limited.")


class QueryAnsweringService:
    """Service to fetch direct answers from knowledge sources based on questions."""
    
    def __init__(self):
        self.request_delay = 1  # Delay between requests
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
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
        
        # YouTube Educational - Scrape actual video links
        youtube_videos = self.scrape_youtube_videos(search_term, max_videos=5)
        answers.extend(youtube_videos)
        
        # Additional sources with scraping
        # Coursera
        coursera_content = self.scrape_coursera_search(search_term)
        if coursera_content:
            answers.extend(coursera_content)
        
        # edX
        edx_content = self.scrape_edx_search(search_term)
        if edx_content:
            answers.extend(edx_content)
        
        # ArXiv papers (for advanced topics)
        if any(term in search_term.lower() for term in ['quantum', 'machine learning', 'ai', 'algorithm']):
            arxiv_papers = self.scrape_arxiv_search(search_term)
            if arxiv_papers:
                answers.extend(arxiv_papers)
        
        # Calculate relevance for each answer
        for answer in answers:
            answer['relevance_score'] = self.calculate_answer_relevance(answer, query, key_words)
        
        # Filter by minimum relevance (0.3) and sort by relevance
        filtered_answers = [a for a in answers if a['relevance_score'] >= 0.3]
        filtered_answers.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return filtered_answers
    
    def scrape_youtube_videos(self, search_term: str, max_videos: int = 5) -> List[Dict[str, Any]]:
        """
        Scrape YouTube for educational video links
        
        Args:
            search_term: Search query
            max_videos: Maximum number of videos to return
            
        Returns:
            List of video dictionaries with links
        """
        videos = []
        
        if not HAS_BEAUTIFULSOUP:
            # Fallback: return search URL
            youtube_query = urllib.parse.quote(f"{search_term} tutorial explanation education")
            videos.append({
                'source': 'YouTube Educational',
                'title': f'YouTube: {search_term.title()} Tutorials',
                'url': f'https://www.youtube.com/results?search_query={youtube_query}',
                'summary': f'Video tutorials and explanations on {search_term} from educational YouTube channels.',
                'type': 'video',
                'relevance_score': 0.65
            })
            return videos
        
        try:
            # YouTube search URL
            youtube_query = urllib.parse.quote(f"{search_term} tutorial explanation education")
            search_url = f"https://www.youtube.com/results?search_query={youtube_query}"
            
            response = requests.get(search_url, timeout=10, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract video links from YouTube search results
            # YouTube uses data attributes for video IDs
            video_links = []
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                if '/watch?v=' in href:
                    video_id = href.split('watch?v=')[1].split('&')[0]
                    video_url = f"https://www.youtube.com/watch?v={video_id}"
                    title = link.get('title', '') or link.get_text(strip=True)
                    
                    if video_url not in video_links and title:
                        video_links.append({
                            'url': video_url,
                            'title': title[:100]  # Truncate long titles
                        })
                        if len(video_links) >= max_videos:
                            break
            
            # If we found videos, create structured results
            if video_links:
                for i, video in enumerate(video_links):
                    videos.append({
                        'source': 'YouTube',
                        'title': video['title'] or f'{search_term.title()} - Video {i+1}',
                        'url': video['url'],
                        'summary': f'Educational video tutorial on {search_term}',
                        'type': 'video',
                        'relevance_score': 0.75 - (i * 0.05)  # Decreasing relevance
                    })
            else:
                # Fallback if scraping fails
                videos.append({
                    'source': 'YouTube Educational',
                    'title': f'YouTube: {search_term.title()} Tutorials',
                    'url': search_url,
                    'summary': f'Search YouTube for video tutorials on {search_term}',
                    'type': 'video',
                    'relevance_score': 0.65
                })
            
            time.sleep(self.request_delay)
            
        except Exception as e:
            print(f"Error scraping YouTube videos: {e}")
            # Fallback
            youtube_query = urllib.parse.quote(f"{search_term} tutorial explanation")
            videos.append({
                'source': 'YouTube Educational',
                'title': f'YouTube: {search_term.title()} Tutorials',
                'url': f'https://www.youtube.com/results?search_query={youtube_query}',
                'summary': f'Video tutorials on {search_term}',
                'type': 'video',
                'relevance_score': 0.65
            })
        
        return videos
    
    def scrape_coursera_search(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Scrape Coursera for course links
        
        Args:
            search_term: Search query
            
        Returns:
            List of course dictionaries
        """
        courses = []
        
        if not HAS_BEAUTIFULSOUP:
            return courses
        
        try:
            search_url = f"https://www.coursera.org/search?query={urllib.parse.quote(search_term)}"
            response = requests.get(search_url, timeout=10, headers=self.headers)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract course links
                for link in soup.find_all('a', href=True, class_=lambda x: x and 'course' in x.lower()):
                    href = link.get('href', '')
                    title = link.get_text(strip=True)
                    
                    if href and title and len(title) > 10:
                        full_url = f"https://www.coursera.org{href}" if href.startswith('/') else href
                        courses.append({
                            'source': 'Coursera',
                            'title': title[:100],
                            'url': full_url,
                            'summary': f'Coursera course on {search_term}',
                            'type': 'course',
                            'relevance_score': 0.70
                        })
                        if len(courses) >= 3:
                            break
            
            time.sleep(self.request_delay)
            
        except Exception as e:
            print(f"Error scraping Coursera: {e}")
        
        return courses
    
    def scrape_edx_search(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Scrape edX for course links
        
        Args:
            search_term: Search query
            
        Returns:
            List of course dictionaries
        """
        courses = []
        
        if not HAS_BEAUTIFULSOUP:
            return courses
        
        try:
            search_url = f"https://www.edx.org/search?q={urllib.parse.quote(search_term)}"
            response = requests.get(search_url, timeout=10, headers=self.headers)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract course links
                for link in soup.find_all('a', href=True):
                    href = link.get('href', '')
                    title = link.get_text(strip=True)
                    
                    if '/course/' in href and title and len(title) > 10:
                        full_url = f"https://www.edx.org{href}" if href.startswith('/') else href
                        courses.append({
                            'source': 'edX',
                            'title': title[:100],
                            'url': full_url,
                            'summary': f'edX course on {search_term}',
                            'type': 'course',
                            'relevance_score': 0.70
                        })
                        if len(courses) >= 3:
                            break
            
            time.sleep(self.request_delay)
            
        except Exception as e:
            print(f"Error scraping edX: {e}")
        
        return courses
    
    def scrape_arxiv_search(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Scrape ArXiv for research papers
        
        Args:
            search_term: Search query
            
        Returns:
            List of paper dictionaries
        """
        papers = []
        
        try:
            # ArXiv API (more reliable than scraping)
            search_url = "http://export.arxiv.org/api/query"
            params = {
                'search_query': f'all:{search_term}',
                'start': 0,
                'max_results': 3,
                'sortBy': 'relevance'
            }
            
            response = requests.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            
            # Parse XML response
            from xml.etree import ElementTree as ET
            root = ET.fromstring(response.content)
            
            # ArXiv namespace
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            for entry in root.findall('atom:entry', ns):
                title_elem = entry.find('atom:title', ns)
                link_elem = entry.find('atom:id', ns)  # ArXiv uses id as URL
                summary_elem = entry.find('atom:summary', ns)
                
                if title_elem is not None and link_elem is not None:
                    papers.append({
                        'source': 'ArXiv',
                        'title': title_elem.text.strip()[:150],
                        'url': link_elem.text.strip(),
                        'summary': summary_elem.text.strip()[:200] if summary_elem is not None else f'Research paper on {search_term}',
                        'type': 'paper',
                        'relevance_score': 0.80
                    })
            
            time.sleep(self.request_delay)
            
        except Exception as e:
            print(f"Error fetching ArXiv papers: {e}")
        
        return papers
    
    def scrape_wikipedia_references(self, wiki_url: str) -> List[Dict[str, Any]]:
        """
        Scrape references from a Wikipedia page
        
        Args:
            wiki_url: Wikipedia page URL
            
        Returns:
            List of reference dictionaries
        """
        references = []
        
        if not HAS_BEAUTIFULSOUP:
            return references
        
        try:
            response = requests.get(wiki_url, timeout=10, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find references section
            ref_section = soup.find('div', {'class': 'reflist'}) or soup.find('ol', {'class': 'references'})
            
            if ref_section:
                for ref in ref_section.find_all('li', {'class': 'reference'}):
                    # Extract external links
                    ref_link = ref.find('a', {'class': 'external'})
                    if ref_link and ref_link.get('href'):
                        ref_text = ref.get_text(strip=True)[:200]
                        references.append({
                            'source': 'Wikipedia Reference',
                            'title': ref_text[:100],
                            'url': ref_link.get('href'),
                            'summary': ref_text,
                            'type': 'reference',
                            'relevance_score': 0.60
                        })
                        if len(references) >= 10:
                            break
            
        except Exception as e:
            print(f"Error scraping Wikipedia references: {e}")
        
        return references
    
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
        
        # Extract references from Wikipedia if available
        references = []
        wiki_answer = next((a for a in answers if a.get('source') == 'Wikipedia'), None)
        if wiki_answer and wiki_answer.get('url'):
            references = self.scrape_wikipedia_references(wiki_answer['url'])
        
        # Categorize results by type
        videos = [a for a in answers if a.get('type') == 'video']
        courses = [a for a in answers if a.get('type') == 'course']
        articles = [a for a in answers if a.get('type') != 'video' and a.get('type') != 'course' and a.get('type') != 'paper']
        papers = [a for a in answers if a.get('type') == 'paper']
        
        return {
            'query': query,
            'key_words': extraction_result['key_words'],
            'technical_terms': extraction_result['technical_terms'],
            'noun_phrases': extraction_result['noun_phrases'],
            'locations': extraction_result['locations'],
            'question_type': extraction_result['question_type'],
            'answers': answers,  # All answers combined
            'videos': videos,  # Video links only
            'courses': courses,  # Course links only
            'articles': articles,  # Article links only
            'papers': papers,  # Research papers only
            'references': references,  # References from Wikipedia
            'total_sources': len(answers),
            'total_videos': len(videos),
            'total_courses': len(courses),
            'total_articles': len(articles),
            'total_papers': len(papers),
            'total_references': len(references)
        }

