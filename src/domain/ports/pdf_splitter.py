"""
PDFSplitter port - Abstract interface for PDF splitting.

This port defines the contract for splitting PDFs into individual pages.
Part of the hexagonal architecture - domain layer.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from src.domain.models.result import Result


class PDFSplitter(ABC):
    """
    Abstract port for PDF splitting operations.

    Implementations of this interface handle splitting PDFs
    into individual pages.
    """

    @abstractmethod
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
        pass
