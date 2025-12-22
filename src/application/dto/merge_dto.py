"""
Data Transfer Objects for Merge operation.

DTOs for transferring merge request/response data between layers.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional
from src.domain.models.job import JobStatus


@dataclass
class MergeRequest:
    """
    Request DTO for merging PDFs.

    Attributes:
        input_paths: List of PDF files to merge (in order)
        output_path: Optional path for merged PDF
    """
    input_paths: List[Path]
    output_path: Optional[Path] = None


@dataclass
class MergeResponse:
    """
    Response DTO for merge operation.

    Attributes:
        job_id: Unique identifier of the job
        status: Current job status
        output_path: Path to the merged PDF (if successful)
        error_message: Error description (if failed)
    """
    job_id: str
    status: JobStatus
    output_path: Optional[Path] = None
    error_message: Optional[str] = None
