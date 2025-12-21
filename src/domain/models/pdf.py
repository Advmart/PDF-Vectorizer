"""
PDF domain model.

This module defines the core PDF entity and its properties according to
the formal specification in prompt.qmd.

Implements properties for Axioms A7 and A8:
- EmbedsFonts: PDF has embedded fonts
- TextOutlined: Text is converted to vector curves
- IllustratorEditable: PDF can be edited in Adobe Illustrator without font issues
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Union


@dataclass(frozen=True)
class PDFProperties:
    """
    Immutable properties of a PDF file.

    Attributes:
        embeds_fonts: Whether the PDF contains embedded fonts
        text_outlined: Whether text has been converted to curves/outlines
        illustrator_editable: Whether PDF is compatible with Illustrator editing
    """
    embeds_fonts: bool = False
    text_outlined: bool = False
    illustrator_editable: bool = False


@dataclass
class PDF:
    """
    PDF domain entity representing a PDF file.

    This is the core domain object for PDF operations according to
    the hexagonal architecture.

    Attributes:
        path: Path to the PDF file (accepts str or Path)
        properties: PDF properties (metadata about the PDF)
    """
    path: Path
    properties: PDFProperties = None

    def __init__(self, path: Union[str, Path], properties: PDFProperties = None):
        """
        Initialize a PDF entity.

        Args:
            path: Path to the PDF file (string or Path object)
            properties: PDF properties (defaults to PDFProperties with default values)
        """
        # Convert string to Path if necessary
        if isinstance(path, str):
            self.path = Path(path)
        else:
            self.path = path

        # Initialize properties if not provided
        if properties is None:
            self.properties = PDFProperties()
        else:
            self.properties = properties

    def __repr__(self) -> str:
        """String representation of the PDF."""
        return f"PDF(path={str(self.path)})"
