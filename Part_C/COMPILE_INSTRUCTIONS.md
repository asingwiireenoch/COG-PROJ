# LaTeX Report Compilation Instructions

## Prerequisites

### Required Software
1. **LaTeX Distribution:**
   - **Windows:** MiKTeX or TeX Live
   - **Mac:** MacTeX
   - **Linux:** TeX Live
   
2. **PDF Viewer:** Any PDF viewer (Adobe Reader, SumatraPDF, etc.)

3. **Text Editor:** Any LaTeX editor (optional but recommended)
   - Overleaf (online)
   - TeXstudio
   - TeXmaker
   - VS Code with LaTeX extension

## Installation

### Windows
1. Download MiKTeX from: https://miktex.org/download
2. Run installer and follow instructions
3. Install all packages when prompted

### Mac
1. Download MacTeX from: https://www.tug.org/mactex/
2. Run installer (large download ~4GB)
3. Follow installation wizard

### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install texlive-full
```

## Compilation Methods

### Method 1: Command Line (Recommended)

#### Windows (Command Prompt or PowerShell)
```cmd
cd Part_C
pdflatex Final_Report.tex
pdflatex Final_Report.tex
```

#### Mac/Linux (Terminal)
```bash
cd Part_C
pdflatex Final_Report.tex
pdflatex Final_Report.tex
```

**Note:** Run `pdflatex` twice to resolve all references and citations.

### Method 2: Using Overleaf (Online)

1. Go to https://www.overleaf.com
2. Create new project
3. Upload `Final_Report.tex` and `images/` folder
4. Click "Recompile" button
5. Download PDF when ready

### Method 3: Using LaTeX Editor

#### TeXstudio
1. Open `Final_Report.tex` in TeXstudio
2. Click "Build & View" (F5)
3. PDF will open automatically

#### VS Code
1. Install "LaTeX Workshop" extension
2. Open `Final_Report.tex`
3. Press Ctrl+Alt+B (or Cmd+Option+B on Mac)
4. PDF will open in preview

## Step-by-Step Compilation

### 1. Prepare Files
```
Part_C/
├── Final_Report.tex
└── images/
    ├── architecture.png
    ├── cognitive_pipeline.png
    ├── ... (all other images)
```

### 2. Navigate to Directory
```bash
cd D:\COG-PROJ\Part_C
```

### 3. First Compilation
```bash
pdflatex Final_Report.tex
```
This generates:
- `Final_Report.aux` (auxiliary file)
- `Final_Report.log` (log file)
- `Final_Report.pdf` (initial PDF)

### 4. Second Compilation
```bash
pdflatex Final_Report.tex
```
This resolves:
- Table of contents
- Cross-references
- Figure/table numbers
- Bibliography (if using BibTeX)

### 5. View PDF
Open `Final_Report.pdf` in your PDF viewer.

## Troubleshooting

### Error: "File not found" for images
**Solution:**
- Ensure `images/` folder exists in same directory as `.tex` file
- Check image file names match exactly (case-sensitive)
- Verify image file extensions (.png, not .PNG)

### Error: "Undefined control sequence"
**Solution:**
- Install missing LaTeX packages
- Run: `tlmgr install <package-name>` (TeX Live)
- Or let MiKTeX install packages automatically

### Error: "Overfull/Underfull hbox"
**Solution:**
- These are warnings, not errors
- PDF will still generate
- Adjust image sizes or text if needed

### Error: "Missing $ inserted"
**Solution:**
- Check for special characters in text
- Escape special characters: `\$`, `\%`, `\&`
- Use `\text{}` for text in math mode

### Images Not Appearing
**Solution:**
1. Check file paths in LaTeX code
2. Verify images exist in `images/` folder
3. Check image file format (PNG or JPG)
4. Ensure no spaces in file names
5. Recompile LaTeX

### Table of Contents Not Updating
**Solution:**
- Run `pdflatex` twice
- Delete `.aux` file and recompile
- Use `\tableofcontents` command

## Advanced Compilation

### With Bibliography (if using BibTeX)
```bash
pdflatex Final_Report.tex
bibtex Final_Report
pdflatex Final_Report.tex
pdflatex Final_Report.tex
```

### Clean Build (Remove Auxiliary Files)
```bash
# Windows
del *.aux *.log *.toc *.lof *.lot

# Mac/Linux
rm *.aux *.log *.toc *.lof *.lot
```

Then recompile:
```bash
pdflatex Final_Report.tex
pdflatex Final_Report.tex
```

## Quick Compilation Script

### Windows (compile.bat)
```batch
@echo off
cd Part_C
pdflatex Final_Report.tex
pdflatex Final_Report.tex
echo Compilation complete!
pause
```

### Mac/Linux (compile.sh)
```bash
#!/bin/bash
cd Part_C
pdflatex Final_Report.tex
pdflatex Final_Report.tex
echo "Compilation complete!"
```

Make executable:
```bash
chmod +x compile.sh
./compile.sh
```

## Output Files

After compilation, you'll have:
- `Final_Report.pdf` - Your final report (keep this!)
- `Final_Report.aux` - Auxiliary file (can delete)
- `Final_Report.log` - Compilation log (can delete)
- `Final_Report.toc` - Table of contents (can delete)
- `Final_Report.lof` - List of figures (can delete)
- `Final_Report.lot` - List of tables (can delete)

## Tips for Success

1. **Always compile twice** to resolve references
2. **Check the .log file** if errors occur
3. **Use consistent image formats** (PNG preferred)
4. **Keep file names simple** (no spaces, special characters)
5. **Test compilation frequently** while writing
6. **Backup your work** before major changes

## Online Alternatives

If you have trouble installing LaTeX locally:

1. **Overleaf** (https://www.overleaf.com)
   - Free account available
   - No installation needed
   - Collaborative editing
   - Automatic compilation

2. **ShareLaTeX** (now part of Overleaf)
   - Same as Overleaf

3. **CoCalc** (https://cocalc.com)
   - Online LaTeX editor
   - Free tier available

## Getting Help

- **LaTeX Stack Exchange:** https://tex.stackexchange.com
- **Overleaf Documentation:** https://www.overleaf.com/learn
- **MiKTeX Help:** https://miktex.org/kb/help
- **TeX Live Guide:** https://www.tug.org/texlive/

## Final Checklist

Before submitting:
- [ ] All images are included and visible
- [ ] Table of contents is complete
- [ ] All figures and tables are numbered correctly
- [ ] References are properly formatted
- [ ] No compilation errors
- [ ] PDF opens correctly
- [ ] Page count is approximately 20 pages
- [ ] All sections are complete

