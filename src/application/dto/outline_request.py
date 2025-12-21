"""
DTOs for Outline operation.

Data Transfer Objects for the application layer.
These objects carry data between layers without business logic.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union


@dataclass
class OutlineRequest:
    """
    Request DTO for outline operation.

    Attributes:
        input_path: Path to the input PDF file
        output_path: Optional path to the output PDF file (will be generated if not provided)
    """
    input_path: Path
    output_path: Optional[Path] = None

    def __init__(self, input_path: Union[str, Path], output_path: Optional[Union[str, Path]] = None):
        """
        Initialize an OutlineRequest.

        Args:
            input_path: Path to input PDF (string or Path)
            output_path: Optional path to output PDF (string or Path)
        """
        self.input_path = Path(input_path) if isinstance(input_path, str) else input_path
        self.output_path = Path(output_path) if isinstance(output_path, str) and output_path else output_path


@dataclass
class OutlineResponse:
    """
    Response DTO for outline operation.

    Attributes:
        success: Whether the operation succeeded
        job_id: ID of the job that processed this request
        output_path: Path to the output PDF (if successful)
        error_message: Error message (if failed)
    """
    success: bool
    job_id: str
    output_path: Optional[Path] = None
    error_message: Optional[str] = None
