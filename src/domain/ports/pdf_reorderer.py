"""
PDFReorderer port - Abstract interface for PDF page reordering.

This port defines the contract for reordering pages within a PDF.
Part of the hexagonal architecture - domain layer.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from src.domain.models.result import Result


class PDFReorderer(ABC):
    """
    Abstract port for PDF page reordering operations.

    Implementations of this interface handle reordering pages
    within a PDF document.
    """

    @abstractmethod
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
        pass
