# LaTeX Report Compilation Guide

## Prerequisites

### Install LaTeX Distribution

**Windows:**
- Download MiKTeX: https://miktex.org/download
- Or TeX Live: https://tug.org/texlive/

**Installation:**
1. Run installer
2. Choose "Complete Installation" for all packages
3. This may take 30-60 minutes (large download)

## Required Screenshots

Add the following screenshots to the `screenshots/` folder:

1. **01-login-screen.png** - Login/authentication screen
2. **02-query-interface.png** - Main query input interface
3. **03-understanding-results.png** - Query understanding display
4. **04-direct-answers.png** - Direct answers with key words
5. **05-learning-path.png** - Personalized learning path
6. **06-recommendations.png** - Recommendation cards
7. **07-quiz-interface.png** - Quiz interface

## Required Images

1. **ucu-logo.png** - Uganda Christian University logo (place in root folder)

## Compiling the LaTeX Document

### Method 1: Using Command Line

```powershell
cd d:\COG-PROJ

# First compilation
pdflatex PROJECT_REPORT.tex

# Second compilation (for references and TOC)
pdflatex PROJECT_REPORT.tex

# Third compilation (if needed for bibliography)
pdflatex PROJECT_REPORT.tex
```

### Method 2: Using LaTeX Editor

**Recommended Editors:**
- TeXstudio (https://www.texstudio.org/)
- Overleaf (online, https://www.overleaf.com/)
- TeXmaker

**Steps:**
1. Open `PROJECT_REPORT.tex` in the editor
2. Click "Build" or press F5
3. Click "View PDF"

### Method 3: Using Overleaf (Online)

1. Go to https://www.overleaf.com/
2. Create free account
3. Create new project
4. Upload `PROJECT_REPORT.tex`
5. Upload screenshot images to `screenshots/` folder
6. Upload UCU logo as `ucu-logo.png`
7. Click "Recompile"
8. Download PDF

## Compilation Commands

### Full Compilation Process

```powershell
# Clean previous builds
Remove-Item *.aux, *.log, *.out, *.toc, *.lof, *.lot -ErrorAction SilentlyContinue

# Compile (run 2-3 times)
pdflatex PROJECT_REPORT.tex
pdflatex PROJECT_REPORT.tex

# View PDF
Start-Process PROJECT_REPORT.pdf
```

### With Bibliography

If you add more references:
```powershell
pdflatex PROJECT_REPORT.tex
bibtex PROJECT_REPORT
pdflatex PROJECT_REPORT.tex
pdflatex PROJECT_REPORT.tex
```

## Troubleshooting

### Common Issues

**Issue 1: Missing Package**
```
Error: ! LaTeX Error: File 'package.sty' not found.
```
**Solution:**
- MiKTeX will auto-install missing packages
- Or manually: `mpm --install=package`

**Issue 2: Missing Screenshots**
```
Error: File `screenshots/01-login-screen.png' not found
```
**Solution:**
- Add all required screenshots to `screenshots/` folder
- Or comment out figure lines temporarily

**Issue 3: UCU Logo Missing**
```
Error: File `ucu-logo.png' not found
```
**Solution:**
- Add UCU logo to root folder
- Or comment out the logo line in title page

### Tips

1. **Run Multiple Times:** LaTeX needs 2-3 runs to resolve all references
2. **Check Logs:** Review `.log` file for errors
3. **Use Editor:** LaTeX editors provide better error messages
4. **Online Option:** Use Overleaf if local installation has issues

## Customization

### Before Compiling

1. **Add Your Name:**
   - Line: `\textbf{[Your Name]}`
   - Replace with: `\textbf{John Doe}`

2. **Add Student ID:**
   - Line: `\textit{Student ID: [Your ID]}`
   - Replace with: `\textit{Student ID: 2021-BSC-001}`

3. **Add Supervisor:**
   - Line: `\textbf{Supervisor:} [Supervisor Name]`
   - Replace with: `\textbf{Supervisor:} Dr. Jane Smith}`

4. **Sign Declaration:**
   - After compiling, print and sign the declaration page

## Output Files

After compilation, you'll have:
- `PROJECT_REPORT.pdf` - The final PDF document
- `PROJECT_REPORT.aux` - Auxiliary file
- `PROJECT_REPORT.log` - Compilation log
- `PROJECT_REPORT.toc` - Table of contents
- `PROJECT_REPORT.lof` - List of figures
- `PROJECT_REPORT.lot` - List of tables

## Final Steps

1. Open `PROJECT_REPORT.pdf`
2. Review all sections
3. Check that all figures display correctly
4. Verify all page numbers are correct
5. Print or submit electronically

## Alternative: Convert to Word

If LaTeX is not available, you can convert to Word:

```powershell
# Using Pandoc
pandoc PROJECT_REPORT.tex -o PROJECT_REPORT.docx
```

Note: Word conversion may not preserve all formatting perfectly.










