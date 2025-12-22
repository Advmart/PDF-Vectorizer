"""
PyPDF Adapter - Infrastructure implementation for PDF operations.

Implements domain ports using PyPDF library for merge, split, and reorder operations.
"""

from pathlib import Path
from typing import List
from src.domain.ports.pdf_merger import PDFMerger
from src.domain.ports.pdf_splitter import PDFSplitter
from src.domain.ports.pdf_reorderer import PDFReorderer
from src.domain.models.result import Result, success, failure
from src.infrastructure.pypdf.operations import merge_pdfs, split_pdf, reorder_pdf


class PyPDFMergerAdapter(PDFMerger):
    """
    Adapter that implements PDFMerger using PyPDF library.

    Translates domain merge requests into PyPDF operations.
    """

    def merge_pdfs(self, input_paths: List[Path], output_path: Path) -> Result[Path, str]:
        """
        Merge multiple PDF files into one.

        Args:
            input_paths: List of PDF files to merge
            output_path: Path to save the merged PDF

        Returns:
            Success[Path] with output path if successful
            Failure[str] with error message if failed
        """
        try:
            # Validate inputs
            for path in input_paths:
                if not path.exists():
                    return failure(f"Input file not found: {path}")

            # Perform merge
            merge_pdfs(input_paths, output_path)

            return success(output_path)

        except ValueError as e:
            return failure(str(e))
        except Exception as e:
            return failure(f"Merge failed: {str(e)}")


class PyPDFSplitterAdapter(PDFSplitter):
    """
    Adapter that implements PDFSplitter using PyPDF library.

    Translates domain split requests into PyPDF operations.
    """

    def split_pdf(self, input_path: Path, output_dir: Path) -> Result[List[Path], str]:
        """
        Split a PDF into individual pages.

        Args:
            input_path: Path to the PDF to split
            output_dir: Directory to save the individual pages

        Returns:
            Success[List[Path]] with list of created files if successful
            Failure[str] with error message if failed
        """
        try:
            # Validate input
            if not input_path.exists():
                return failure(f"Input file not found: {input_path}")

            # Perform split
            result_paths = split_pdf(input_path, output_dir)

            return success(result_paths)

        except FileNotFoundError as e:
            return failure(str(e))
        except Exception as e:
            return failure(f"Split failed: {str(e)}")


class PyPDFReordererAdapter(PDFReorderer):
    """
    Adapter that implements PDFReorderer using PyPDF library.

    Translates domain reorder requests into PyPDF operations.
    """

    def reorder_pdf(self, input_path: Path, output_path: Path, page_order: List[int]) -> Result[Path, str]:
        """
        Reorder pages in a PDF.

        Args:
            input_path: Path to the input PDF
            output_path: Path to save the reordered PDF
            page_order: List of page numbers in desired order (0-indexed)

        Returns:
            Success[Path] with output path if successful
            Failure[str] with error message if failed
        """
        try:
            # Validate input
            if not input_path.exists():
                return failure(f"Input file not found: {input_path}")

            # Perform reorder
            reorder_pdf(input_path, output_path, page_order)

            return success(output_path)

        except (FileNotFoundError, ValueError) as e:
            return failure(str(e))
        except Exception as e:
            return failure(f"Reorder failed: {str(e)}")
