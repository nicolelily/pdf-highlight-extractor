#!/usr/bin/env python3
"""
PDF Highlight Extractor
Extracts highlights and annotations from PDF files (e.g., from Apple Books)
"""

import fitz  # PyMuPDF
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Any


def extract_highlights(pdf_path: str) -> List[Dict[str, Any]]:
    """
    Extract all highlights and annotations from a PDF file.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        List of dictionaries containing highlight information
    """
    highlights = []
    
    try:
        # Open the PDF
        doc = fitz.open(pdf_path)
        
        # Iterate through each page
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Get all annotations on the page
            annotations = page.annots()
            
            if annotations:
                for annot in annotations:
                    # Get annotation type
                    annot_type = annot.type[0]  # Returns tuple (type_number, type_name)
                    
                    # Focus on highlight annotations (type 8)
                    # Also includes underline (9), strikeout (10), and squiggly (11)
                    if annot_type in [8, 9, 10, 11]:
                        highlight_info = {
                            'page': page_num + 1,
                            'type': annot.type[1],
                            'color': annot.colors.get('stroke') if annot.colors else None,
                        }
                        
                        # Try to extract the highlighted text
                        # Get the annotation rectangle
                        rect = annot.rect
                        
                        # Extract text from the highlighted area
                        highlighted_text = page.get_textbox(rect)
                        if highlighted_text:
                            highlight_info['text'] = highlighted_text.strip()
                        
                        # Get annotation comment/note if available
                        if annot.info.get('content'):
                            highlight_info['note'] = annot.info['content']
                        
                        # Get creation date if available
                        if annot.info.get('creationDate'):
                            highlight_info['date'] = annot.info['creationDate']
                        
                        highlights.append(highlight_info)
        
        doc.close()
        
    except Exception as e:
        print(f"Error processing PDF: {e}", file=sys.stderr)
        return []
    
    return highlights


def format_highlights(highlights: List[Dict[str, Any]], output_format: str = 'text') -> str:
    """
    Format highlights for display.
    
    Args:
        highlights: List of highlight dictionaries
        output_format: Output format ('text' or 'markdown')
        
    Returns:
        Formatted string of highlights
    """
    if not highlights:
        return "No highlights found in the PDF."
    
    output = []
    
    if output_format == 'markdown':
        output.append("# PDF Highlights\n")
        for i, highlight in enumerate(highlights, 1):
            output.append(f"## Highlight {i} (Page {highlight['page']})\n")
            if 'text' in highlight:
                output.append(f"> {highlight['text']}\n")
            if 'note' in highlight:
                output.append(f"**Note:** {highlight['note']}\n")
            if 'type' in highlight:
                output.append(f"*Type: {highlight['type']}*\n")
            output.append("---\n")
    else:
        output.append(f"Found {len(highlights)} highlight(s):\n")
        for i, highlight in enumerate(highlights, 1):
            output.append(f"\n[{i}] Page {highlight['page']}")
            if 'type' in highlight:
                output.append(f" ({highlight['type']})")
            output.append("\n")
            if 'text' in highlight:
                output.append(f"    {highlight['text']}\n")
            if 'note' in highlight:
                output.append(f"    Note: {highlight['note']}\n")
    
    return ''.join(output)


def save_highlights(highlights: List[Dict[str, Any]], output_path: str, output_format: str = 'text'):
    """
    Save highlights to a file.
    
    Args:
        highlights: List of highlight dictionaries
        output_path: Path to save the output file
        output_format: Output format ('text' or 'markdown')
    """
    formatted = format_highlights(highlights, output_format)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(formatted)
    
    print(f"Highlights saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Extract highlights and annotations from PDF files'
    )
    parser.add_argument(
        'pdf_file',
        help='Path to the PDF file'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output file path (if not specified, prints to console)'
    )
    parser.add_argument(
        '-f', '--format',
        choices=['text', 'markdown'],
        default='text',
        help='Output format (default: text)'
    )
    
    args = parser.parse_args()
    
    # Check if PDF file exists
    pdf_path = Path(args.pdf_file)
    if not pdf_path.exists():
        print(f"Error: PDF file not found: {args.pdf_file}", file=sys.stderr)
        sys.exit(1)
    
    # Extract highlights
    print(f"Extracting highlights from: {args.pdf_file}")
    highlights = extract_highlights(str(pdf_path))
    
    # Output results
    if args.output:
        save_highlights(highlights, args.output, args.format)
    else:
        print(format_highlights(highlights, args.format))


if __name__ == '__main__':
    main()
