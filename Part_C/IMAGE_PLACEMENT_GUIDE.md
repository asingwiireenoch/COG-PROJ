# Image Placement Guide for LaTeX Report

## Overview
This guide explains where to place UI screenshots and diagrams in the LaTeX report.

## Directory Structure
Create the following directory structure:
```
Part_C/
├── Final_Report.tex
└── images/
    ├── architecture.png
    ├── cognitive_pipeline.png
    ├── intent_classification.png
    ├── knowledge_graph.png
    ├── ui_main.png
    ├── ui_results.png
    ├── screenshot_login.png
    ├── screenshot_query.png
    ├── screenshot_recommendations.png
    ├── screenshot_learning_path.png
    └── screenshot_quiz.png
```

## Required Images

### 1. System Architecture Diagram
**File:** `images/architecture.png`
**Location in Report:** Section 3.1 (Figure 3.1)
**Description:** Three-tier architecture diagram showing:
- Presentation Layer (React Frontend)
- Application Layer (Flask Backend)
- Cognitive Processing Layer
- Data Layer

**How to Create:**
- Use draw.io, Lucidchart, or similar tool
- Export as PNG at 300 DPI
- Recommended size: 1200x800 pixels

### 2. Cognitive Processing Pipeline
**File:** `images/cognitive_pipeline.png`
**Location in Report:** Section 3.2 (Figure 3.2)
**Description:** Flow diagram showing:
- User Query → Understand → Reason → Learn → Interact → Results

**How to Create:**
- Flowchart showing the four cognitive pillars
- Arrows indicating data flow
- Export as PNG at 300 DPI

### 3. Intent Classification Performance
**File:** `images/intent_classification.png`
**Location in Report:** Section 4.3.1 (Figure 4.1)
**Description:** Chart showing:
- Confusion matrix or performance metrics
- Precision, Recall, F1-Score visualization

**How to Create:**
- Use matplotlib, seaborn, or Excel
- Bar chart or confusion matrix
- Export as PNG at 300 DPI

### 4. Knowledge Graph Visualization
**File:** `images/knowledge_graph.png`
**Location in Report:** Section 4.4.1 (Figure 4.2)
**Description:** Network graph showing:
- Nodes (concepts)
- Edges (relationships)
- Color-coded by topic or difficulty

**How to Create:**
- Use NetworkX with matplotlib
- Or Gephi, Cytoscape
- Export as PNG at 300 DPI

### 5. Main User Interface
**File:** `images/ui_main.png`
**Location in Report:** Section 4.6.1 (Figure 4.3)
**Description:** Screenshot of:
- Main query interface
- Header with Elimu Hub logo
- Search box
- Example queries

**How to Capture:**
1. Open the application in browser
2. Take full-page screenshot
3. Use browser extension or Snipping Tool
4. Save as PNG

### 6. Query Results Display
**File:** `images/ui_results.png`
**Location in Report:** Section 4.6.1 (Figure 4.4)
**Description:** Screenshot showing:
- Query input
- Understanding results
- Recommendations cards
- Learning path

**How to Capture:**
1. Enter a query (e.g., "Explain quantum computing")
2. Wait for results to load
3. Take screenshot of results section
4. Save as PNG

### 7. Login Interface
**File:** `images/screenshot_login.png`
**Location in Report:** Section 5.1 (Figure 5.1)
**Description:** Screenshot of:
- Login dialog
- Username and password fields
- Login button

**How to Capture:**
1. Click login icon in header
2. Capture the login dialog
3. Save as PNG

### 8. Query Input Interface
**File:** `images/screenshot_query.png`
**Location in Report:** Section 5.1 (Figure 5.2)
**Description:** Screenshot showing:
- Query input box
- Example queries
- Explore button

**How to Capture:**
1. Navigate to main page
2. Capture the query input section
3. Save as PNG

### 9. Recommendations Display
**File:** `images/screenshot_recommendations.png`
**Location in Report:** Section 5.1 (Figure 5.3)
**Description:** Screenshot showing:
- Multiple recommendation cards
- Videos, articles, courses sections
- Key words highlighted

**How to Capture:**
1. Enter a query and get results
2. Scroll to recommendations section
3. Capture multiple recommendation cards
4. Save as PNG

### 10. Learning Path Visualization
**File:** `images/screenshot_learning_path.png`
**Location in Report:** Section 5.1 (Figure 5.4)
**Description:** Screenshot showing:
- Step-by-step learning path
- Numbered steps
- Resource links

**How to Capture:**
1. Enter a query that generates a learning path
2. Scroll to learning path section
3. Capture the full learning path
4. Save as PNG

### 11. Quiz Interface
**File:** `images/screenshot_quiz.png`
**Location in Report:** Section 5.1 (Figure 5.5)
**Description:** Screenshot showing:
- Quiz dialog
- Question and options
- Navigation buttons

**How to Capture:**
1. Click on a quiz
2. Capture the quiz dialog
3. Show question and answer options
4. Save as PNG

## Image Specifications

### Technical Requirements
- **Format:** PNG (preferred) or JPG
- **Resolution:** Minimum 300 DPI
- **Color Mode:** RGB
- **File Size:** Keep under 2MB per image
- **Dimensions:** 
  - Full-width images: 1200-1600 pixels wide
  - Half-width images: 600-800 pixels wide

### Quality Guidelines
- Use high-quality screenshots (no blur)
- Ensure text is readable
- Use consistent browser zoom (100%)
- Remove browser UI elements if possible
- Use consistent color scheme

## Capturing Screenshots

### Browser Extensions
- **Chrome:** Full Page Screen Capture
- **Firefox:** Fireshot
- **Edge:** Built-in screenshot tool

### Manual Methods
1. **Windows:** Snipping Tool or Win+Shift+S
2. **Mac:** Cmd+Shift+4
3. **Linux:** Screenshot tool or GIMP

### Tips
- Use full-screen mode for cleaner screenshots
- Hide browser bookmarks bar
- Use consistent window size
- Capture at native resolution
- Crop unnecessary white space

## Adding Images to LaTeX

### Method 1: Place Images in images/ Folder
```latex
\includegraphics[width=0.9\textwidth]{images/ui_main.png}
```

### Method 2: Use Absolute Paths (if needed)
```latex
\includegraphics[width=0.9\textwidth]{/path/to/images/ui_main.png}
```

### Method 3: Adjust Image Size
```latex
% Full width
\includegraphics[width=\textwidth]{images/ui_main.png}

% Half width
\includegraphics[width=0.5\textwidth]{images/ui_main.png}

% Specific width
\includegraphics[width=12cm]{images/ui_main.png}
```

## Image Optimization

### Before Adding to LaTeX
1. **Compress Images:**
   - Use TinyPNG or ImageOptim
   - Reduce file size without losing quality
   - Target: < 500KB per image

2. **Crop Unnecessary Areas:**
   - Remove browser chrome
   - Focus on relevant UI elements
   - Maintain aspect ratio

3. **Enhance Readability:**
   - Adjust brightness/contrast if needed
   - Ensure text is sharp
   - Use consistent styling

## Troubleshooting

### Images Not Appearing
- Check file paths (case-sensitive on Linux/Mac)
- Ensure images/ folder exists
- Verify file extensions (.png not .PNG)
- Check LaTeX compilation errors

### Images Too Large/Small
- Adjust `width` parameter
- Use `scale` parameter: `\includegraphics[scale=0.8]{...}`
- Use `height` parameter: `\includegraphics[height=10cm]{...}`

### Poor Image Quality
- Use higher resolution source
- Export at 300 DPI minimum
- Avoid upscaling low-res images
- Use PNG for screenshots (better than JPG)

## Quick Checklist

- [ ] Create `images/` folder in `Part_C/` directory
- [ ] Capture all 11 required screenshots
- [ ] Create architecture and pipeline diagrams
- [ ] Generate performance charts
- [ ] Optimize all images (compress, crop)
- [ ] Verify all file names match LaTeX references
- [ ] Test LaTeX compilation with images
- [ ] Ensure all images are readable and clear

## Example Screenshot Workflow

1. **Start Application:**
   ```bash
   cd Part_B/backend
   python app.py
   
   cd Part_B/frontend
   npm start
   ```

2. **Open Browser:**
   - Navigate to http://localhost:3000
   - Use full-screen mode

3. **Capture Screenshots:**
   - Login interface
   - Main query page
   - Query results
   - Learning path
   - Quiz interface

4. **Save Images:**
   - Save to `Part_C/images/` folder
   - Use descriptive names matching LaTeX references
   - Verify file extensions

5. **Compile LaTeX:**
   ```bash
   pdflatex Final_Report.tex
   pdflatex Final_Report.tex  # Run twice for references
   ```

## Additional Resources

- **LaTeX Graphics:** https://www.overleaf.com/learn/latex/Inserting_Images
- **Image Tools:** GIMP, ImageMagick, TinyPNG
- **Diagram Tools:** draw.io, Lucidchart, PlantUML
- **Screenshot Tools:** ShareX, Greenshot, Flameshot

