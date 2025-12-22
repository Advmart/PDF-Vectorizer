"""
ReorderService - Domain service for reordering PDF pages.

Orchestrates the reorder operation following domain logic.
Part of hexagonal architecture - domain layer.
"""

from pathlib import Path
from src.domain.models.job import Job
from src.domain.models.result import Success, Failure
from src.domain.ports.pdf_reorderer import PDFReorderer
from src.domain.ports.job_repository import JobRepository


class ReorderService:
    """
    Domain service for PDF reorder operations.

    Orchestrates the execution of reorder jobs, managing state
    transitions and coordinating with the PDF reorderer adapter.
    """

    def __init__(self, pdf_reorderer: PDFReorderer, job_repository: JobRepository):
        """
        Initialize ReorderService.

        Args:
            pdf_reorderer: Adapter that performs actual reordering
            job_repository: Repository for job persistence
        """
        self.pdf_reorderer = pdf_reorderer
        self.job_repository = job_repository

    def execute(self, job: Job) -> Job:
        """
        Execute a reorder job.

        Manages job state transitions and coordinates with the reorderer adapter.

        Args:
            job: The reorder job to execute

        Returns:
            The updated job with COMPLETED or FAILED status
        """
        # Start the job (PENDING -> RUNNING)
        job.start()

        # Validate page_order is provided
        if not job.page_order:
            job.fail(error_message="Page order is required for reorder operation")
            return job

        # Generate output path if not provided
        output_path = job.output_path
        if not output_path:
            output_path = self._generate_output_path(job.input_path)

        # Execute reorder operation
        result = self.pdf_reorderer.reorder_pdf(
            input_path=job.input_path,
            output_path=output_path,
            page_order=job.page_order
        )

        # Update job based on result
        if isinstance(result, Success):
            job.complete(output_path=result.value)
        else:  # Failure
            job.fail(error_message=result.error)

        return job

    def _generate_output_path(self, input_path: Path) -> Path:
        """
        Generate output path for reordered PDF.

        Args:
            input_path: The input file path

        Returns:
            Path for the reordered output file
        """
        # Generate path like: input_dir/input_name_reordered.pdf
        parent = input_path.parent
        stem = input_path.stem
        return parent / f"{stem}_reordered.pdf"
