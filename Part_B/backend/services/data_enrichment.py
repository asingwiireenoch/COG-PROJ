"""
Data Enrichment Service
Fetches educational content from open sources to enrich the knowledge base
Includes web scraping to extract links, references, and actual content
"""

import requests
import json
import time
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Try to import web scraping libraries
try:
    from bs4 import BeautifulSoup
    HAS_BEAUTIFULSOUP = True
except ImportError:
    HAS_BEAUTIFULSOUP = False
    print("Warning: beautifulsoup4 not installed. Install with: pip install beautifulsoup4")

# Try to import wikipedia library, fallback if not available
try:
    import wikipedia
    HAS_WIKIPEDIA = True
except ImportError:
    HAS_WIKIPEDIA = False
    print("Warning: wikipedia library not installed. Will use Wikipedia API directly.")


class DataEnrichmentService:
    """Service to fetch and enrich educational content from open sources"""
    
    def __init__(self):
        self.wikipedia_cache = {}
        self.request_delay = 1  # Delay between requests to be respectful
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
    def fetch_wikipedia_content(self, topic: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """
        Fetch educational content from Wikipedia
        
        Args:
            topic: Topic to search for
            max_results: Maximum number of articles to fetch
            
        Returns:
            List of educational content dictionaries
        """
        if HAS_WIKIPEDIA:
            return self._fetch_with_wikipedia_lib(topic, max_results)
        else:
            return self._fetch_with_wikipedia_api(topic, max_results)
    
    def _fetch_with_wikipedia_lib(self, topic: str, max_results: int) -> List[Dict[str, Any]]:
        """Fetch using wikipedia library"""
        try:
            search_results = wikipedia.search(topic, results=max_results)
            content_items = []
            
            for title in search_results:
                try:
                    page = wikipedia.page(title, auto_suggest=False)
                    
                    content_item = {
                        "id": f"wiki_{title.lower().replace(' ', '_').replace('/', '_')}",
                        "title": page.title,
                        "type": "article",
                        "topic": topic.lower(),
                        "difficulty": self._infer_difficulty(page.content),
                        "url": page.url,
                        "description": page.summary[:300] + "..." if len(page.summary) > 300 else page.summary,
                        "concepts": self._extract_concepts(page.content, topic),
                        "prerequisites": [],
                        "local_relevance": self._generate_local_relevance(topic, page.summary),
                        "source": "Wikipedia",
                        "content_length": len(page.content)
                    }
                    
                    content_items.append(content_item)
                    time.sleep(self.request_delay)
                    
                except (wikipedia.exceptions.DisambiguationError, wikipedia.exceptions.PageError):
                    continue
                except Exception as e:
                    print(f"Error fetching Wikipedia page {title}: {e}")
                    continue
                    
            return content_items
            
        except Exception as e:
            print(f"Error searching Wikipedia for {topic}: {e}")
            return []
    
    def _fetch_with_wikipedia_api(self, topic: str, max_results: int) -> List[Dict[str, Any]]:
        """Fetch using Wikipedia API directly with web scraping for links and references"""
        try:
            # Search Wikipedia
            search_url = "https://en.wikipedia.org/api/rest_v1/page/summary/"
            search_api = "https://en.wikipedia.org/w/api.php"
            
            # Get search results
            params = {
                'action': 'query',
                'list': 'search',
                'srsearch': topic,
                'format': 'json',
                'srlimit': max_results
            }
            
            response = requests.get(search_api, params=params, timeout=10, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            content_items = []
            search_results = data.get('query', {}).get('search', [])
            
            for result in search_results:
                try:
                    title = result['title']
                    # Get page summary
                    page_url = f"{search_url}{title.replace(' ', '_')}"
                    page_response = requests.get(page_url, timeout=10, headers=self.headers)
                    
                    if page_response.status_code == 200:
                        page_data = page_response.json()
                        full_page_url = page_data.get('content_urls', {}).get('desktop', {}).get('page', f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}")
                        
                        # Scrape the full page for links and references
                        links, references = self._scrape_wikipedia_page(full_page_url)
                        
                        content_item = {
                            "id": f"wiki_{title.lower().replace(' ', '_').replace('/', '_')}",
                            "title": page_data.get('title', title),
                            "type": "article",
                            "topic": topic.lower(),
                            "difficulty": self._infer_difficulty(page_data.get('extract', '')),
                            "url": full_page_url,
                            "description": page_data.get('extract', '')[:300] + "..." if len(page_data.get('extract', '')) > 300 else page_data.get('extract', ''),
                            "concepts": self._extract_concepts(page_data.get('extract', ''), topic),
                            "prerequisites": [],
                            "local_relevance": self._generate_local_relevance(topic, page_data.get('extract', '')),
                            "source": "Wikipedia",
                            "content_length": len(page_data.get('extract', '')),
                            "links": links[:20],  # Limit to top 20 links
                            "references": references[:15]  # Limit to top 15 references
                        }
                        
                        content_items.append(content_item)
                        time.sleep(self.request_delay)
                        
                except Exception as e:
                    print(f"Error fetching Wikipedia page {result.get('title', 'unknown')}: {e}")
                    continue
                    
            return content_items
            
        except Exception as e:
            print(f"Error searching Wikipedia API for {topic}: {e}")
            return []
    
    def _scrape_wikipedia_page(self, url: str) -> tuple[List[str], List[str]]:
        """
        Scrape Wikipedia page to extract links and references
        
        Returns:
            Tuple of (links, references)
        """
        links = []
        references = []
        
        if not HAS_BEAUTIFULSOUP:
            return links, references
        
        try:
            response = requests.get(url, timeout=10, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract internal Wikipedia links (educational content)
            main_content = soup.find('div', {'id': 'mw-content-text'})
            if main_content:
                # Get all links
                for link in main_content.find_all('a', href=True):
                    href = link.get('href', '')
                    text = link.get_text(strip=True)
                    
                    # Filter for Wikipedia internal links (educational)
                    if href.startswith('/wiki/') and not href.startswith('/wiki/File:') and not href.startswith('/wiki/Category:'):
                        full_link = f"https://en.wikipedia.org{href}"
                        if full_link not in links and text:
                            links.append(full_link)
                
                # Extract references
                references_section = soup.find('div', {'class': 'reflist'}) or soup.find('ol', {'class': 'references'})
                if references_section:
                    for ref in references_section.find_all('li', {'class': 'reference'}):
                        ref_text = ref.get_text(strip=True)
                        # Extract citation links
                        ref_link = ref.find('a', {'class': 'external'})
                        if ref_link and ref_link.get('href'):
                            references.append(ref_link.get('href'))
                        elif ref_text:
                            references.append(ref_text[:200])  # Truncate long references
            
        except Exception as e:
            print(f"Error scraping Wikipedia page {url}: {e}")
        
        return links, references
    
    def fetch_educational_topics(self, topics: List[str]) -> List[Dict[str, Any]]:
        """
        Fetch educational content for multiple topics
        
        Args:
            topics: List of topics to fetch content for
            
        Returns:
            Combined list of educational content
        """
        all_content = []
        
        for topic in topics:
            print(f"Fetching content for: {topic}")
            content = self.fetch_wikipedia_content(topic, max_results=2)
            all_content.extend(content)
            time.sleep(self.request_delay)  # Delay between topics
            
        return all_content
    
    def _infer_difficulty(self, content: str) -> str:
        """Infer difficulty level from content"""
        content_lower = content.lower()
        
        beginner_keywords = ['introduction', 'basic', 'fundamental', 'overview', 'getting started']
        advanced_keywords = ['advanced', 'complex', 'sophisticated', 'algorithm', 'implementation', 'optimization']
        
        beginner_count = sum(1 for kw in beginner_keywords if kw in content_lower)
        advanced_count = sum(1 for kw in advanced_keywords if kw in content_lower)
        
        if advanced_count > beginner_count * 2:
            return "advanced"
        elif beginner_count > advanced_count:
            return "beginner"
        else:
            return "intermediate"
    
    def _extract_concepts(self, content: str, main_topic: str) -> List[str]:
        """Extract key concepts from content"""
        # Simple keyword extraction (can be enhanced with NLP)
        concepts = [main_topic.lower()]
        
        # Common technical terms
        tech_terms = [
            'algorithm', 'data structure', 'machine learning', 'neural network',
            'blockchain', 'cryptography', 'database', 'network', 'security',
            'optimization', 'analysis', 'design', 'implementation'
        ]
        
        content_lower = content.lower()
        for term in tech_terms:
            if term in content_lower:
                concepts.append(term)
                
        return list(set(concepts))[:10]  # Limit to 10 concepts
    
    def _generate_local_relevance(self, topic: str, summary: str) -> str:
        """Generate local relevance description for Ugandan context"""
        topic_lower = topic.lower()
        summary_lower = summary.lower()
        
        relevance_templates = {
            'quantum computing': 'Quantum computing can optimize supply chains and logistics for Ugandan agriculture and market distribution',
            'machine learning': 'Machine learning applications in crop disease detection, market price prediction, and healthcare diagnostics for Uganda',
            'blockchain': 'Blockchain technology can improve transparency in supply chains, land registry, and financial services in Uganda',
            'artificial intelligence': 'AI can enhance agricultural productivity, healthcare delivery, and educational access in Uganda',
            'data science': 'Data science can help analyze agricultural patterns, market trends, and public health data in Uganda',
            'cybersecurity': 'Cybersecurity is crucial for protecting digital infrastructure and financial systems in Uganda',
            'cloud computing': 'Cloud computing can reduce IT costs and improve accessibility for Ugandan businesses and institutions',
            'internet of things': 'IoT can enable smart agriculture, water management, and infrastructure monitoring in Uganda'
        }
        
        # Check for direct match
        for key, value in relevance_templates.items():
            if key in topic_lower:
                return value
        
        # Generate generic relevance
        return f"Applications of {topic} can address challenges in Ugandan agriculture, healthcare, education, and economic development"
    
    def fetch_khan_academy_resources(self, topic: str) -> List[Dict[str, Any]]:
        """
        Fetch educational content from Khan Academy (via web scraping)
        Note: Khan Academy doesn't have a public API, so we scrape search results
        """
        content_items = []
        try:
            # Khan Academy search URL
            search_url = f"https://www.khanacademy.org/search?page_search_query={topic.replace(' ', '+')}"
            
            # Try to scrape actual content
            links = []
            if HAS_BEAUTIFULSOUP:
                try:
                    response = requests.get(search_url, timeout=10, headers=self.headers)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        # Extract course links
                        for link in soup.find_all('a', href=True):
                            href = link.get('href', '')
                            if '/computing/' in href or '/science/' in href or '/math/' in href:
                                full_link = f"https://www.khanacademy.org{href}" if href.startswith('/') else href
                                if full_link not in links:
                                    links.append(full_link)
                except Exception as e:
                    print(f"Error scraping Khan Academy: {e}")
            
            content_item = {
                "id": f"khan_{topic.lower().replace(' ', '_')}",
                "title": f"Khan Academy: {topic.title()}",
                "type": "course",
                "topic": topic.lower(),
                "difficulty": "beginner",
                "url": search_url,
                "description": f"Free educational resources on {topic} from Khan Academy, including videos, exercises, and articles.",
                "concepts": [topic.lower()],
                "prerequisites": [],
                "local_relevance": f"Khan Academy provides free, accessible learning resources on {topic} that can benefit students in Uganda",
                "source": "Khan Academy",
                "content_length": 0,
                "links": links[:10] if links else [],
                "references": []
            }
            content_items.append(content_item)
        except Exception as e:
            print(f"Error fetching Khan Academy resources for {topic}: {e}")
        
        return content_items
    
    def fetch_mit_ocw_resources(self, topic: str) -> List[Dict[str, Any]]:
        """
        Fetch educational content from MIT OpenCourseWare
        """
        content_items = []
        try:
            # MIT OCW search
            search_url = f"https://ocw.mit.edu/search/?q={topic.replace(' ', '+')}"
            
            content_item = {
                "id": f"mit_ocw_{topic.lower().replace(' ', '_')}",
                "title": f"MIT OpenCourseWare: {topic.title()}",
                "type": "course",
                "topic": topic.lower(),
                "difficulty": "intermediate",
                "url": search_url,
                "description": f"Free MIT course materials on {topic} including lecture notes, assignments, and exams.",
                "concepts": [topic.lower()],
                "prerequisites": [],
                "local_relevance": f"MIT OpenCourseWare provides world-class educational materials on {topic} accessible to students worldwide, including Uganda",
                "source": "MIT OpenCourseWare",
                "content_length": 0
            }
            content_items.append(content_item)
        except Exception as e:
            print(f"Error fetching MIT OCW resources for {topic}: {e}")
        
        return content_items
    
    def fetch_coursera_free_resources(self, topic: str) -> List[Dict[str, Any]]:
        """
        Fetch free courses from Coursera
        """
        content_items = []
        try:
            # Coursera free courses search
            search_url = f"https://www.coursera.org/search?query={topic.replace(' ', '+')}&productDifficultyLevel=Beginner&productType=Course"
            
            content_item = {
                "id": f"coursera_{topic.lower().replace(' ', '_')}",
                "title": f"Coursera Free Courses: {topic.title()}",
                "type": "course",
                "topic": topic.lower(),
                "difficulty": "beginner",
                "url": search_url,
                "description": f"Free online courses on {topic} from top universities and companies on Coursera.",
                "concepts": [topic.lower()],
                "prerequisites": [],
                "local_relevance": f"Coursera offers free courses on {topic} that can enhance skills for Ugandan students and professionals",
                "source": "Coursera",
                "content_length": 0
            }
            content_items.append(content_item)
        except Exception as e:
            print(f"Error fetching Coursera resources for {topic}: {e}")
        
        return content_items
    
    def fetch_edx_resources(self, topic: str) -> List[Dict[str, Any]]:
        """
        Fetch free courses from edX
        """
        content_items = []
        try:
            # edX free courses search
            search_url = f"https://www.edx.org/search?q={topic.replace(' ', '+')}"
            
            content_item = {
                "id": f"edx_{topic.lower().replace(' ', '_')}",
                "title": f"edX Free Courses: {topic.title()}",
                "type": "course",
                "topic": topic.lower(),
                "difficulty": "intermediate",
                "url": search_url,
                "description": f"Free online courses on {topic} from leading universities on edX platform.",
                "concepts": [topic.lower()],
                "prerequisites": [],
                "local_relevance": f"edX provides free access to university-level courses on {topic} for learners in Uganda",
                "source": "edX",
                "content_length": 0
            }
            content_items.append(content_item)
        except Exception as e:
            print(f"Error fetching edX resources for {topic}: {e}")
        
        return content_items
    
    def fetch_openstax_resources(self, topic: str) -> List[Dict[str, Any]]:
        """
        Fetch free textbooks from OpenStax
        """
        content_items = []
        try:
            # OpenStax search
            search_url = f"https://openstax.org/search?q={topic.replace(' ', '+')}"
            
            content_item = {
                "id": f"openstax_{topic.lower().replace(' ', '_')}",
                "title": f"OpenStax: {topic.title()} Textbooks",
                "type": "textbook",
                "topic": topic.lower(),
                "difficulty": "intermediate",
                "url": search_url,
                "description": f"Free, peer-reviewed textbooks on {topic} from OpenStax, suitable for college-level learning.",
                "concepts": [topic.lower()],
                "prerequisites": [],
                "local_relevance": f"OpenStax provides free, high-quality textbooks on {topic} that can support education in Uganda",
                "source": "OpenStax",
                "content_length": 0
            }
            content_items.append(content_item)
        except Exception as e:
            print(f"Error fetching OpenStax resources for {topic}: {e}")
        
        return content_items
    
    def fetch_youtube_educational_resources(self, topic: str) -> List[Dict[str, Any]]:
        """
        Fetch educational YouTube resources
        """
        content_items = []
        try:
            # YouTube search for educational content
            search_url = f"https://www.youtube.com/results?search_query={topic.replace(' ', '+')}+tutorial+education"
            
            content_item = {
                "id": f"youtube_{topic.lower().replace(' ', '_')}",
                "title": f"YouTube Educational Videos: {topic.title()}",
                "type": "video",
                "topic": topic.lower(),
                "difficulty": "beginner",
                "url": search_url,
                "description": f"Educational video tutorials on {topic} from YouTube, including lectures, tutorials, and demonstrations.",
                "concepts": [topic.lower()],
                "prerequisites": [],
                "local_relevance": f"YouTube provides free video tutorials on {topic} accessible to students in Uganda with internet access",
                "source": "YouTube",
                "content_length": 0
            }
            content_items.append(content_item)
        except Exception as e:
            print(f"Error fetching YouTube resources for {topic}: {e}")
        
        return content_items
    
    def fetch_educational_topics(self, topics: List[str]) -> List[Dict[str, Any]]:
        """
        Fetch educational content for multiple topics from multiple open sources
        
        Args:
            topics: List of topics to fetch content for
            
        Returns:
            Combined list of educational content from all sources
        """
        all_content = []
        
        for topic in topics:
            print(f"Fetching content for: {topic}")
            
            # Fetch from Wikipedia
            wiki_content = self.fetch_wikipedia_content(topic, max_results=2)
            all_content.extend(wiki_content)
            time.sleep(self.request_delay)
            
            # Fetch from Khan Academy
            khan_content = self.fetch_khan_academy_resources(topic)
            all_content.extend(khan_content)
            time.sleep(self.request_delay)
            
            # Fetch from MIT OCW
            mit_content = self.fetch_mit_ocw_resources(topic)
            all_content.extend(mit_content)
            time.sleep(self.request_delay)
            
            # Fetch from Coursera
            coursera_content = self.fetch_coursera_free_resources(topic)
            all_content.extend(coursera_content)
            time.sleep(self.request_delay)
            
            # Fetch from edX
            edx_content = self.fetch_edx_resources(topic)
            all_content.extend(edx_content)
            time.sleep(self.request_delay)
            
            # Fetch from OpenStax
            openstax_content = self.fetch_openstax_resources(topic)
            all_content.extend(openstax_content)
            time.sleep(self.request_delay)
            
            # Fetch from YouTube Educational
            youtube_content = self.fetch_youtube_educational_resources(topic)
            all_content.extend(youtube_content)
            time.sleep(self.request_delay)
            
        return all_content
    
    def enrich_with_open_educational_resources(self) -> List[Dict[str, Any]]:
        """
        Fetch educational content from various open sources
        
        Returns:
            List of enriched educational content
        """
        # Key topics for computing students
        topics = [
            'quantum computing',
            'machine learning',
            'artificial intelligence',
            'blockchain',
            'data science',
            'cybersecurity',
            'cloud computing',
            'internet of things',
            'neural networks',
            'algorithm design',
            'database systems',
            'computer networks',
            'software engineering',
            'web development',
            'mobile development'
        ]
        
        print("Fetching educational content from open sources...")
        print("Sources: Wikipedia, Khan Academy, MIT OCW, Coursera, edX, OpenStax, YouTube")
        enriched_content = self.fetch_educational_topics(topics)
        
        print(f"Fetched {len(enriched_content)} educational resources from open sources")
        return enriched_content
    
    def scrape_educational_links(self, url: str, max_links: int = 20) -> List[str]:
        """
        Scrape educational links from a webpage
        
        Args:
            url: URL to scrape
            max_links: Maximum number of links to extract
            
        Returns:
            List of educational links
        """
        links = []
        
        if not HAS_BEAUTIFULSOUP:
            return links
        
        try:
            response = requests.get(url, timeout=10, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract all links
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                text = link.get_text(strip=True)
                
                # Filter for educational domains
                educational_domains = [
                    'wikipedia.org', 'khanacademy.org', 'coursera.org', 'edx.org',
                    'mit.edu', 'stanford.edu', 'youtube.com', 'openstax.org',
                    'arxiv.org', 'ieee.org', 'acm.org', 'github.com'
                ]
                
                # Convert relative to absolute URLs
                if href.startswith('/'):
                    # Try to construct absolute URL
                    from urllib.parse import urljoin
                    href = urljoin(url, href)
                
                if any(domain in href.lower() for domain in educational_domains):
                    if href not in links and text:
                        links.append(href)
                        if len(links) >= max_links:
                            break
                            
        except Exception as e:
            print(f"Error scraping links from {url}: {e}")
        
        return links
    
    def extract_references_from_text(self, text: str) -> List[str]:
        """
        Extract reference URLs and citations from text
        
        Args:
            text: Text content to extract references from
            
        Returns:
            List of reference URLs
        """
        references = []
        
        # Pattern for URLs
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        urls = re.findall(url_pattern, text)
        references.extend(urls)
        
        # Pattern for citations (e.g., [1], [2], etc.)
        citation_pattern = r'\[(\d+)\]'
        citations = re.findall(citation_pattern, text)
        if citations:
            references.extend([f"Citation [{c}]" for c in citations[:10]])
        
        return list(set(references))[:20]  # Remove duplicates and limit
    
    def merge_with_existing_content(self, existing_content: List[Dict[str, Any]], 
                                   new_content: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Merge new content with existing content, avoiding duplicates
        
        Args:
            existing_content: Existing educational content
            new_content: Newly fetched content
            
        Returns:
            Merged content list
        """
        existing_ids = {item.get('id') for item in existing_content}
        
        merged = existing_content.copy()
        
        for item in new_content:
            if item.get('id') not in existing_ids:
                merged.append(item)
                existing_ids.add(item.get('id'))
        
        return merged


def create_enriched_dataset():
    """Create enriched dataset with open-source content"""
    service = DataEnrichmentService()
    
    # Load existing content
    data_dir = Path(__file__).parent.parent.parent.parent / "data"
    existing_file = data_dir / "educational_content.json"
    
    existing_content = []
    if existing_file.exists():
        with open(existing_file, 'r', encoding='utf-8') as f:
            existing_content = json.load(f)
    
    # Fetch new content
    new_content = service.enrich_with_open_educational_resources()
    
    # Merge content
    enriched_content = service.merge_with_existing_content(existing_content, new_content)
    
    # Save enriched content
    with open(existing_file, 'w', encoding='utf-8') as f:
        json.dump(enriched_content, f, indent=2, ensure_ascii=False)
    
    print(f"Enriched dataset created with {len(enriched_content)} total resources")
    return enriched_content


if __name__ == '__main__':
    create_enriched_dataset()

