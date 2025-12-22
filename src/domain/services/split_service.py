"""
SplitService - Domain service for splitting PDFs.

Orchestrates the split operation following domain logic.
Part of hexagonal architecture - domain layer.
"""

from pathlib import Path
from src.domain.models.job import Job
from src.domain.models.result import Success, Failure
from src.domain.ports.pdf_splitter import PDFSplitter
from src.domain.ports.job_repository import JobRepository


class SplitService:
    """
    Domain service for PDF split operations.

    Orchestrates the execution of split jobs, managing state
    transitions and coordinating with the PDF splitter adapter.
    """

    def __init__(self, pdf_splitter: PDFSplitter, job_repository: JobRepository):
        """
        Initialize SplitService.

        Args:
            pdf_splitter: Adapter that performs actual splitting
            job_repository: Repository for job persistence
        """
        self.pdf_splitter = pdf_splitter
        self.job_repository = job_repository

    def execute(self, job: Job) -> Job:
        """
        Execute a split job.

        Manages job state transitions and coordinates with the splitter adapter.

        Args:
            job: The split job to execute

        Returns:
            The updated job with COMPLETED or FAILED status
        """
        # Start the job (PENDING -> RUNNING)
        job.start()

        # Generate output directory if not provided
        output_dir = job.output_path
        if not output_dir:
            output_dir = self._generate_output_dir(job.input_path)

        # Execute split operation
        result = self.pdf_splitter.split_pdf(
            input_path=job.input_path,
            output_dir=output_dir
        )

        # Update job based on result
        if isinstance(result, Success):
            # For split, we return the directory as output_path
            job.complete(output_path=output_dir)
        else:  # Failure
            job.fail(error_message=result.error)

        return job

    def _generate_output_dir(self, input_path: Path) -> Path:
        """
        Generate output directory for split pages.

        Args:
            input_path: The input file path

        Returns:
            Path for the output directory
        """
        # Generate path like: input_dir/input_name_split/
        parent = input_path.parent
        stem = input_path.stem
        return parent / f"{stem}_split"
