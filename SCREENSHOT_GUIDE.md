# Screenshot Guide for LaTeX Report

## Required Screenshots

The LaTeX report requires the following screenshots. This guide helps you capture them properly.

## How to Take Screenshots

### Method 1: Running System (Recommended)

1. **Ensure Both Servers Running:**
   ```powershell
   # Backend on http://localhost:5000
   # Frontend on http://localhost:3001
   ```

2. **Open Browser:**
   - Navigate to http://localhost:3001

3. **Take Screenshots:**
   - Use Windows Snipping Tool (Win + Shift + S)
   - Or browser's screenshot feature
   - Save to `d:\COG-PROJ\screenshots\` folder

### Method 2: Browser DevTools

1. Open browser (Chrome/Edge)
2. Press F12 to open DevTools
3. Press Ctrl + Shift + P
4. Type "screenshot"
5. Select "Capture full size screenshot"
6. Save to screenshots folder

## Screenshot Checklist

### 1. Login Screen (`01-login-screen.png`)

**What to capture:**
- Authentication dialog
- Username and password fields
- "Create account" and "Sign in" buttons
- Backend connection status
- Header with Elimu Hub logo

**Steps:**
1. Navigate to http://localhost:3001
2. Ensure you're logged out
3. Authentication dialog should be visible
4. Take screenshot

### 2. Query Interface (`02-query-interface.png`)

**What to capture:**
- Main query input text area
- "Explore" button
- Example queries
- Header with user profile
- Clean, empty state

**Steps:**
1. Sign in to the system
2. Clear any previous results
3. Focus on the query input section
4. Take screenshot

### 3. Understanding Results (`03-understanding-results.png`)

**What to capture:**
- Intent classification result
- Learning level detected
- Concepts extracted
- Local context indicator

**Steps:**
1. Enter query: "Explain quantum computing and its applications in Uganda"
2. Click "Explore"
3. Wait for results
4. Scroll to "Understanding Your Query" section
5. Take screenshot of this section

### 4. Direct Answers (`04-direct-answers.png`)

**What to capture:**
- Key words identified
- Technical terms
- Direct answers from sources
- Relevance scores
- Source attribution

**Steps:**
1. Same query as above
2. Scroll to "Key Words Identified & Direct Answers" section
3. Take screenshot showing key words and answers

### 5. Learning Path (`05-learning-path.png`)

**What to capture:**
- Learning path stages (Foundation, Intermediate, Advanced)
- Step-by-step progression
- Resource cards with descriptions
- Difficulty indicators

**Steps:**
1. Scroll to "Your Personalized Learning Path" section
2. Ensure at least 2 stages are visible
3. Take screenshot showing the stepper and resources

### 6. Recommendations (`06-recommendations.png`)

**What to capture:**
- Recommendation cards grid
- Resource titles and descriptions
- Type, difficulty, and source tags
- Relevance scores
- Feedback buttons
- "Open Link" buttons

**Steps:**
1. Scroll to "All Learning Resources" section
2. Ensure multiple recommendation cards visible
3. Take screenshot showing the grid layout

### 7. Quiz Interface (`07-quiz-interface.png`)

**What to capture:**
- Quiz dialog
- Question text
- Multiple choice options
- Navigation buttons
- Progress indicator

**Steps:**
1. Click "Admin Panel" (book icon) in header
2. Create or select a quiz
3. Click "Open Quiz"
4. Take screenshot of quiz dialog

## Alternative: If System Not Running

If you cannot run the system, use these alternatives:

### Option 1: Use Build Folder Screenshots

If screenshots were taken during development, they may be in:
- Browser cache
- Temp folders
- Previous test runs

### Option 2: Create Mockups

Use design tools to create mockups:
- Figma: https://www.figma.com/
- Draw.io: https://app.diagrams.net/
- PowerPoint with screenshots of UI components

### Option 3: Diagrams Instead

Replace screenshot figures with system diagrams showing:
- UI component layouts
- Screen flows
- Interface wireframes

## Screenshot Specifications

### Technical Requirements

- **Format:** PNG (preferred) or JPG
- **Resolution:** 1920x1080 or higher
- **File Size:** < 5MB per image
- **Color:** Full color (24-bit)

### Quality Guidelines

- Ensure text is readable
- Capture full relevant section
- No personal information visible
- Clean, professional appearance
- Good lighting/contrast

## Saving Screenshots

Save all screenshots with exact filenames:

```
d:\COG-PROJ\screenshots\
├── 01-login-screen.png
├── 02-query-interface.png
├── 03-understanding-results.png
├── 04-direct-answers.png
├── 05-learning-path.png
├── 06-recommendations.png
└── 07-quiz-interface.png
```

## UCU Logo

### Getting UCU Logo

1. **Official Source:** Contact UCU IT department
2. **Website:** Screenshot from UCU website
3. **Alternative:** Use a placeholder graduation cap icon

### Logo Specifications

- **Format:** PNG with transparent background (preferred)
- **Filename:** `ucu-logo.png`
- **Location:** `d:\COG-PROJ\` (root folder)
- **Size:** 500x500 pixels or higher
- **Aspect Ratio:** Square or rectangular

## Verification

Before compiling LaTeX:

```powershell
cd d:\COG-PROJ

# Check screenshots exist
Get-ChildItem screenshots\*.png | Select-Object Name

# Check UCU logo exists
Test-Path ucu-logo.png
```

Should show all 7 screenshots and logo.

## Compiling Without Screenshots

If you need to compile before screenshots are ready:

1. **Comment Out Figure Lines:**
   - Open `PROJECT_REPORT.tex`
   - Comment out `\includegraphics` lines
   - Use `%` at start of line

2. **Or Create Placeholders:**
   - Create blank images with correct names
   - Add text "Screenshot Coming Soon"

## Final Checklist

Before final compilation:

- [ ] All 7 screenshots captured
- [ ] Screenshots saved with correct filenames
- [ ] UCU logo obtained and saved
- [ ] Screenshots folder in correct location
- [ ] Images are clear and readable
- [ ] No personal/sensitive information visible
- [ ] Ready to compile LaTeX










