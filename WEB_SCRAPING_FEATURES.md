# Web Scraping Features for Query Results

## Overview
The system now uses web scraping to gather real-time recommendations, videos, courses, articles, research papers, and references from multiple sources when users ask questions.

## Features Implemented

### 1. Multi-Source Web Scraping

When a user asks a question, the system automatically scrapes:

#### Videos (YouTube)
- Scrapes actual YouTube video links from search results
- Extracts video titles and URLs
- Returns up to 5 most relevant videos
- Includes relevance scoring

#### Courses (Coursera, edX)
- Scrapes course links from Coursera
- Scrapes course links from edX
- Extracts course titles and descriptions
- Returns up to 3 courses per platform

#### Articles (Wikipedia, Khan Academy, MIT OCW)
- Scrapes Wikipedia pages for content
- Extracts summaries and links
- Gets Khan Academy search results
- Gets MIT OpenCourseWare materials

#### Research Papers (ArXiv)
- Uses ArXiv API to fetch research papers
- Returns relevant papers for technical topics
- Includes paper titles, URLs, and summaries

#### References
- Scrapes Wikipedia references section
- Extracts citation links
- Returns external reference URLs

### 2. Categorized Results Display

The frontend displays results in organized sections:

1. **Videos Section**
   - YouTube video cards with thumbnails
   - Direct links to watch videos
   - Relevance scores displayed

2. **Courses Section**
   - Coursera and edX course cards
   - Course descriptions
   - Direct enrollment links

3. **Articles Section**
   - Wikipedia articles
   - Khan Academy resources
   - MIT OCW materials
   - Relevance scores

4. **Research Papers Section**
   - ArXiv papers
   - Paper titles and summaries
   - Direct PDF links

5. **References Section**
   - Wikipedia citations
   - External reference links
   - Academic sources

### 3. User Selection

All results are:
- **Clickable**: Click any card to open the resource
- **Categorized**: Organized by type (video, course, article, paper, reference)
- **Scored**: Relevance scores help users choose
- **Accessible**: Direct links to all resources

## Implementation Details

### Backend Service (`query_answering.py`)

#### New Methods:
- `scrape_youtube_videos()`: Scrapes YouTube for video links
- `scrape_coursera_search()`: Scrapes Coursera for courses
- `scrape_edx_search()`: Scrapes edX for courses
- `scrape_arxiv_search()`: Fetches ArXiv papers via API
- `scrape_wikipedia_references()`: Extracts references from Wikipedia

#### Enhanced `answer_question()` Method:
Returns categorized results:
```python
{
    'videos': [...],      # Video links
    'courses': [...],     # Course links
    'articles': [...],    # Article links
    'papers': [...],      # Research papers
    'references': [...],  # Citations and references
    'total_videos': 5,
    'total_courses': 3,
    'total_articles': 4,
    'total_papers': 2,
    'total_references': 10
}
```

### Frontend Display (`App.js`)

#### New Components:
- Video cards with play icons
- Course cards with book icons
- Article cards with article icons
- Paper cards with description icons
- Reference list with link icons

#### Features:
- Grid layout for cards
- Click to open in new tab
- Relevance scores displayed
- Source attribution
- Summary text for each resource

## Usage Example

### User Query:
"Explain quantum computing and show applications in Uganda"

### System Response:
1. **Videos**: 5 YouTube tutorial videos on quantum computing
2. **Courses**: 3 Coursera/edX courses on quantum computing
3. **Articles**: 4 Wikipedia and educational articles
4. **Papers**: 2 ArXiv research papers
5. **References**: 10 citation links from Wikipedia

### User Experience:
- User sees all options organized by type
- Can click any card to open the resource
- Relevance scores help prioritize
- All sources are clearly labeled

## Technical Requirements

### Python Packages:
```bash
pip install beautifulsoup4 requests
```

### Dependencies:
- BeautifulSoup4 for HTML parsing
- Requests for HTTP requests
- ArXiv API for research papers

## Benefits

1. **Real-Time Data**: Always fresh content from web sources
2. **Multiple Options**: Users can choose from various resource types
3. **Comprehensive**: Covers videos, courses, articles, papers, and references
4. **User Choice**: Users select what works best for them
5. **Relevance Scoring**: Helps users prioritize resources

## Future Enhancements

1. **Video Thumbnails**: Display YouTube video thumbnails
2. **Course Ratings**: Show course ratings and reviews
3. **Paper Citations**: Display citation counts
4. **Offline Caching**: Cache popular queries
5. **User Preferences**: Remember user's preferred source types

