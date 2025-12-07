# Converting PROJECT_REPORT.md to Word Document

## Method 1: Using Microsoft Word (Easiest)

1. **Open Microsoft Word**
2. **File → Open**
3. Navigate to: `d:\COG-PROJ\PROJECT_REPORT.md`
4. Word will automatically convert the markdown to a formatted document
5. **Review and Format:**
   - Check headings are properly formatted
   - Adjust table formatting if needed
   - Add page numbers (Insert → Page Number)
   - Add table of contents (References → Table of Contents)
6. **Save As:** `PROJECT_REPORT.docx`

## Method 2: Using Pandoc (Recommended for Best Results)

### Install Pandoc:
```powershell
# Using Chocolatey
choco install pandoc

# Or download from: https://pandoc.org/installing.html
```

### Convert:
```powershell
cd d:\COG-PROJ
pandoc PROJECT_REPORT.md -o PROJECT_REPORT.docx --reference-doc=reference.docx
```

### With Custom Styling:
```powershell
pandoc PROJECT_REPORT.md -o PROJECT_REPORT.docx `
  --toc `
  --toc-depth=3 `
  --number-sections `
  --highlight-style=tango
```

## Method 3: Online Converters

1. Go to: https://www.markdowntoword.com/
2. Upload `PROJECT_REPORT.md`
3. Download the converted `.docx` file

## Method 4: Using VS Code Extension

1. Install "Markdown PDF" extension in VS Code
2. Open `PROJECT_REPORT.md`
3. Right-click → "Markdown PDF: Export (docx)"

## Recommended Formatting After Conversion

1. **Title Page:**
   - Center align title
   - Add your name and date
   - Add university logo if available

2. **Table of Contents:**
   - Auto-generate from headings
   - Update before final submission

3. **Page Setup:**
   - Margins: 1 inch all sides
   - Font: Times New Roman, 12pt (or Arial, 11pt)
   - Line spacing: 1.5 or double

4. **Headers/Footers:**
   - Add page numbers
   - Add report title in header

5. **Figures and Tables:**
   - Add captions
   - Reference in text
   - Center align

6. **References:**
   - Format according to your citation style
   - Add bibliography if needed











