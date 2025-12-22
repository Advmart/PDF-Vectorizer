"""
MergeService - Domain service for merging PDFs.

Orchestrates the merge operation following domain logic.
Part of hexagonal architecture - domain layer.
"""

from pathlib import Path
from typing import List
from src.domain.models.job import Job
from src.domain.models.result import Success, Failure
from src.domain.ports.pdf_merger import PDFMerger
from src.domain.ports.job_repository import JobRepository


class MergeService:
    """
    Domain service for PDF merge operations.

    Orchestrates the execution of merge jobs, managing state
    transitions and coordinating with the PDF merger adapter.
    """

    def __init__(self, pdf_merger: PDFMerger, job_repository: JobRepository):
        """
        Initialize MergeService.

        Args:
            pdf_merger: Adapter that performs actual merging
            job_repository: Repository for job persistence
        """
        self.pdf_merger = pdf_merger
        self.job_repository = job_repository

    def execute(self, job: Job) -> Job:
        """
        Execute a merge job.

        Manages job state transitions and coordinates with the merger adapter.

        Args:
            job: The merge job to execute

        Returns:
            The updated job with COMPLETED or FAILED status
        """
        # Start the job (PENDING -> RUNNING)
        job.start()

        # Collect all input files
        input_paths = [job.input_path]
        if job.additional_inputs:
            input_paths.extend(job.additional_inputs)

        # Generate output path if not provided
        output_path = job.output_path
        if not output_path:
            output_path = self._generate_output_path(job.input_path)

        # Execute merge operation
        result = self.pdf_merger.merge_pdfs(
            input_paths=input_paths,
            output_path=output_path
        )

        # Update job based on result
        if isinstance(result, Success):
            job.complete(output_path=result.value)
        else:  # Failure
            job.fail(error_message=result.error)

        return job

    def _generate_output_path(self, input_path: Path) -> Path:
        """
        Generate output path for merged PDF.

        Args:
            input_path: The first input file path

        Returns:
            Path for the merged output file
        """
        # Generate path like: input_dir/input_name_merged.pdf
        parent = input_path.parent
        stem = input_path.stem
        return parent / f"{stem}_merged.pdf"
