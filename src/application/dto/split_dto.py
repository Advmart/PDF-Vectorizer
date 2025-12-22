"""
Data Transfer Objects for Split operation.

DTOs for transferring split request/response data between layers.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List
from src.domain.models.job import JobStatus


@dataclass
class SplitRequest:
    """
    Request DTO for splitting PDF into individual pages.

    Attributes:
        input_path: Path to the PDF to split
        output_dir: Optional directory for the split pages
    """
    input_path: Path
    output_dir: Optional[Path] = None


@dataclass
class SplitResponse:
    """
    Response DTO for split operation.

    Attributes:
        job_id: Unique identifier of the job
        status: Current job status
        output_dir: Directory containing the split pages (if successful)
        page_count: Number of pages created
        error_message: Error description (if failed)
    """
    job_id: str
    status: JobStatus
    output_dir: Optional[Path] = None
    page_count: int = 0
    error_message: Optional[str] = None
