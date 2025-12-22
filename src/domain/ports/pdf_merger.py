"""
PDFMerger port - Abstract interface for PDF merging.

This port defines the contract for merging multiple PDF files.
Part of the hexagonal architecture - domain layer.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from src.domain.models.result import Result


class PDFMerger(ABC):
    """
    Abstract port for PDF merging operations.

    Implementations of this interface handle the actual merging
    of multiple PDF files into a single document.
    """

    @abstractmethod
    def merge_pdfs(self, input_paths: List[Path], output_path: Path) -> Result[Path, str]:
        """
        Merge multiple PDF files into one.

        Args:
            input_paths: List of PDF files to merge (in order)
            output_path: Path where the merged PDF should be saved

        Returns:
            Success[Path] with output path if successful
            Failure[str] with error message if failed
        """
        pass
