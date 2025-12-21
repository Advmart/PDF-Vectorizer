"""
PDF Processor port (interface).

This module defines the port (interface) for PDF processing according to
hexagonal architecture. The domain layer defines what it needs, and
infrastructure will provide concrete implementations.

This follows the Dependency Inversion Principle: the domain doesn't depend
on infrastructure details like Ghostscript.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from src.domain.models.result import Result


class PDFProcessor(ABC):
    """
    Abstract interface for PDF processing operations.

    This port defines the contract that any PDF processing adapter
    must implement. Concrete implementations (e.g., GhostscriptAdapter)
    will live in the infrastructure layer.
    """

    @abstractmethod
    def process_outline(self, input_path: Path, output_path: Path) -> Result[Path, str]:
        """
        Convert text in PDF to vector curves (outline operation).

        This operation implements the core functionality described in
        Axiom A7 and A8: converting embedded fonts to outlined paths
        for Illustrator compatibility.

        Args:
            input_path: Path to the input PDF file
            output_path: Path where the output PDF should be saved

        Returns:
            Result[Path, str]: Success with output path, or Failure with error message

        Raises:
            Should not raise exceptions - return Failure instead
        """
        pass
