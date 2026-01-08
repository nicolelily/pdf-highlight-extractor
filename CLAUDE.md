# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Python command-line tool to extract highlights and annotations from PDF files, particularly useful for PDFs highlighted in Apple Books. The tool uses PyMuPDF (fitz) to parse PDF annotations and export them to text or Markdown format.

## Development Commands

### Setup
```bash
pip install pymupdf
```

Or with virtual environment:
```bash
source .venv/bin/activate  # On macOS/Linux
pip install pymupdf
```

### Running the tool
```bash
# Basic usage (display in console)
python extract_highlights.py path/to/file.pdf

# Save to file
python extract_highlights.py path/to/file.pdf -o highlights.txt

# Save as Markdown
python extract_highlights.py path/to/file.pdf -o highlights.md -f markdown
```

## Architecture

This is a single-file Python script (`extract_highlights.py`) with three main functions:

1. **`extract_highlights(pdf_path)`** - Core extraction logic that:
   - Opens PDF using PyMuPDF (fitz)
   - Iterates through pages and finds annotation objects
   - Filters for annotation types 8 (highlights), 9 (underlines), 10 (strikeouts), and 11 (squiggly underlines)
   - Uses `page.get_textbox(rect)` to extract text from annotation rectangles
   - Collects annotation metadata (page number, type, color, notes, creation date)

2. **`format_highlights(highlights, output_format)`** - Formatting layer that supports:
   - Text format: Numbered list with page references and indented text
   - Markdown format: Hierarchical structure with blockquotes and metadata

3. **`save_highlights(highlights, output_path, output_format)`** - File I/O wrapper

The script uses PyMuPDF's annotation API where:
- `page.annots()` returns annotation objects
- `annot.type[0]` is the numeric type code
- `annot.rect` provides the bounding rectangle for text extraction
- `annot.info` contains metadata like comments and dates
