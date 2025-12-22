"""
Data Transfer Objects for Reorder operation.

DTOs for transferring reorder request/response data between layers.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List
from src.domain.models.job import JobStatus


@dataclass
class ReorderRequest:
    """
    Request DTO for reordering PDF pages.

    Attributes:
        input_path: Path to the PDF to reorder
        page_order: List of page numbers in desired order (0-indexed)
        output_path: Optional path for reordered PDF
    """
    input_path: Path
    page_order: List[int]
    output_path: Optional[Path] = None


@dataclass
class ReorderResponse:
    """
    Response DTO for reorder operation.

    Attributes:
        job_id: Unique identifier of the job
        status: Current job status
        output_path: Path to the reordered PDF (if successful)
        error_message: Error description (if failed)
    """
    job_id: str
    status: JobStatus
    output_path: Optional[Path] = None
    error_message: Optional[str] = None
