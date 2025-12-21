"""
PDF manipulation operations using PyPDF.

This module provides functions for merging, splitting, and reordering PDFs
using the PyPDF library.
"""

from pathlib import Path
from typing import List
from pypdf import PdfReader, PdfWriter


def merge_pdfs(input_paths: List[Path], output_path: Path) -> None:
    """
    Merge multiple PDF files into one.

    Args:
        input_paths: List of PDF files to merge
        output_path: Path to save the merged PDF

    Raises:
        FileNotFoundError: If any input file doesn't exist
        ValueError: If input_paths is empty
    """
    if not input_paths:
        raise ValueError("At least one input PDF is required for merging")

    # Validate all inputs exist
    for path in input_paths:
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {path}")

    # Create PDF writer
    writer = PdfWriter()

    # Add all pages from all PDFs
    for pdf_path in input_paths:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            writer.add_page(page)

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write merged PDF
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)


def split_pdf(input_path: Path, output_dir: Path) -> List[Path]:
    """
    Split a PDF into individual pages.

    Args:
        input_path: Path to the PDF to split
        output_dir: Directory to save the individual pages

    Returns:
        List of paths to the created PDF files

    Raises:
        FileNotFoundError: If input file doesn't exist
    """
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # Read input PDF
    reader = PdfReader(input_path)
    num_pages = len(reader.pages)

    output_paths = []
    base_name = input_path.stem

    # Create a separate PDF for each page
    for page_num in range(num_pages):
        writer = PdfWriter()
        writer.add_page(reader.pages[page_num])

        # Generate output filename (page_0001.pdf, page_0002.pdf, etc.)
        output_path = output_dir / f"{base_name}_page_{page_num + 1:04d}.pdf"

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        output_paths.append(output_path)

    return output_paths


def reorder_pdf(input_path: Path, output_path: Path, page_order: List[int]) -> None:
    """
    Reorder pages in a PDF.

    Args:
        input_path: Path to the input PDF
        output_path: Path to save the reordered PDF
        page_order: List of page numbers in desired order (0-indexed)

    Raises:
        FileNotFoundError: If input file doesn't exist
        ValueError: If page_order is invalid
    """
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    # Read input PDF
    reader = PdfReader(input_path)
    num_pages = len(reader.pages)

    # Validate page_order
    if not page_order:
        raise ValueError("page_order cannot be empty")

    if len(page_order) != num_pages:
        raise ValueError(
            f"page_order must contain exactly {num_pages} pages, got {len(page_order)}"
        )

    if set(page_order) != set(range(num_pages)):
        raise ValueError(
            f"page_order must contain all page indices from 0 to {num_pages - 1}"
        )

    # Create writer and add pages in new order
    writer = PdfWriter()
    for page_index in page_order:
        writer.add_page(reader.pages[page_index])

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write reordered PDF
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
