# Web Scraping Implementation for Educational Content

## Overview
This document describes the web scraping functionality implemented to extract educational content, links, and references from open educational sources to achieve the project objectives.

## Implementation Details

### 1. Data Enrichment Service (`Part_B/backend/services/data_enrichment.py`)

#### Enhanced Features:
- **Wikipedia Scraping**: Extracts actual content, links, and references from Wikipedia pages
- **Link Extraction**: Scrapes internal Wikipedia links and external educational links
- **Reference Extraction**: Extracts citations and references from scraped pages
- **Content Parsing**: Uses BeautifulSoup to parse HTML and extract structured data

#### Key Functions:

##### `_scrape_wikipedia_page(url)`
- Scrapes Wikipedia pages using BeautifulSoup
- Extracts main content from `mw-content-text` div
- Extracts internal Wikipedia links (educational content)
- Extracts references from reference sections
- Returns tuple of (links, references)

##### `scrape_educational_links(url, max_links)`
- Extracts educational links from any webpage
- Filters links by educational domains:
  - wikipedia.org, khanacademy.org, coursera.org, edx.org
  - mit.edu, stanford.edu, youtube.com, openstax.org
  - arxiv.org, ieee.org, acm.org, github.com
- Converts relative URLs to absolute URLs

##### `extract_references_from_text(text)`
- Extracts URLs from text using regex patterns
- Extracts citation patterns (e.g., [1], [2])
- Returns list of unique references

### 2. B1 Data Pipeline Notebook (`Part_B/notebooks/B1_Data_Pipeline.ipynb`)

#### New Sections Added:

##### Section 1: Web Scraping Functions
- `scrape_wikipedia_page(topic, max_results)`: Scrapes Wikipedia for educational content
  - Searches Wikipedia API for topics
  - Scrapes each page to extract:
    - Text content (first 5 paragraphs)
    - Internal Wikipedia links (up to 15)
    - References from reference sections (up to 10)
    - Concepts from content analysis
  - Returns structured educational content with links and references

- `extract_links_from_url(url, max_links)`: Extracts educational links from any URL
- `extract_references_from_text(text)`: Extracts references from text content

##### Section 2: Link and Reference Analysis
- `analyze_links_and_references(content)`: Analyzes all links and references
  - Categorizes links by domain
  - Categorizes references by source
  - Provides statistics and top sources

##### Section 3: Enhanced Data Preprocessing
- `clean_links(links)`: Validates and cleans link lists
- `clean_references(refs)`: Validates and cleans reference lists
- Updated `preprocess_content()` to include links and references in output

##### Section 4: Enhanced Data Export
- Exports main content to JSON and CSV
- **NEW**: Exports links separately to `educational_links.csv`
- **NEW**: Exports references separately to `educational_references.csv`

## Data Structure

### Educational Content Item (Enhanced)
```json
{
  "id": "wiki_quantum_computing",
  "title": "Quantum Computing",
  "type": "article",
  "topic": "quantum computing",
  "difficulty": "intermediate",
  "url": "https://en.wikipedia.org/wiki/Quantum_computing",
  "description": "Summary text...",
  "concepts": ["quantum computing", "qubits", "superposition"],
  "prerequisites": [],
  "local_relevance": "Applications for Uganda...",
  "source": "Wikipedia",
  "content_length": 5000,
  "links": [
    "https://en.wikipedia.org/wiki/Qubit",
    "https://en.wikipedia.org/wiki/Quantum_superposition",
    ...
  ],
  "references": [
    "https://arxiv.org/abs/...",
    "Citation [1]",
    ...
  ]
}
```

### Links CSV Export (`educational_links.csv`)
```csv
resource_id,resource_title,link
wiki_quantum_computing,Quantum Computing,https://en.wikipedia.org/wiki/Qubit
wiki_quantum_computing,Quantum Computing,https://en.wikipedia.org/wiki/Quantum_superposition
...
```

### References CSV Export (`educational_references.csv`)
```csv
resource_id,resource_title,reference
wiki_quantum_computing,Quantum Computing,https://arxiv.org/abs/...
wiki_quantum_computing,Quantum Computing,Citation [1]
...
```

## Usage

### Via Backend API
```bash
POST /api/data/enrich
{
  "topics": ["quantum computing", "machine learning"]
}
```

### Via Python Script
```python
from services.data_enrichment import DataEnrichmentService

service = DataEnrichmentService()
content = service.fetch_educational_topics(["quantum computing"])
# Content includes links and references
```

### Via Notebook
Run `Part_B/notebooks/B1_Data_Pipeline.ipynb` to:
1. Scrape Wikipedia for educational content
2. Extract links and references
3. Clean and preprocess data
4. Export to JSON, CSV, and separate link/reference files

## Requirements

### Python Packages
```bash
pip install beautifulsoup4 requests wikipedia
```

### Optional
- `wikipedia` library for easier Wikipedia access (falls back to API if not available)
- `beautifulsoup4` is required for web scraping functionality

## Benefits

1. **Real Data**: Extracts actual content from educational sources
2. **Link Discovery**: Discovers related educational resources automatically
3. **Reference Tracking**: Captures citations and references for academic integrity
4. **Scalable**: Can scrape multiple topics and sources
5. **Respectful**: Includes rate limiting and proper headers
6. **Structured**: Outputs clean, structured data ready for cognitive processing

## Statistics

After running the pipeline:
- **Links Extracted**: Varies by topic (typically 10-20 per Wikipedia page)
- **References Extracted**: Varies by topic (typically 5-15 per Wikipedia page)
- **Sources**: Wikipedia, Khan Academy, Coursera, edX, MIT OCW, OpenStax, YouTube
- **Export Formats**: JSON, CSV, Links CSV, References CSV

## Integration with Cognitive System

The scraped links and references are:
1. **Stored** in the educational content database
2. **Used** by the reasoning engine for knowledge graph construction
3. **Displayed** in the frontend for user exploration
4. **Analyzed** for concept relationships and learning paths

## Future Enhancements

1. Scrape additional sources (arXiv, IEEE Xplore, ACM Digital Library)
2. Extract images and diagrams from pages
3. Parse PDF references and citations
4. Implement caching to reduce redundant requests
5. Add support for multilingual content (Luganda, Swahili)

