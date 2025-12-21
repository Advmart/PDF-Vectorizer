"""
Outline Service - Domain Service.

This service orchestrates the Outline operation, which converts text
in PDFs to vector curves for Illustrator compatibility.

Implements business logic for Axioms A7 and A8 from the formal specification.
"""

from pathlib import Path
from src.domain.models.job import Job, JobStatus
from src.domain.models.result import Success, Failure
from src.domain.ports.pdf_processor import PDFProcessor


class OutlineService:
    """
    Domain service for orchestrating the Outline operation.

    This service coordinates the PDF outline conversion process,
    managing job state transitions and delegating actual PDF processing
    to the PDFProcessor port (implemented in infrastructure layer).
    """

    def __init__(self, pdf_processor: PDFProcessor):
        """
        Initialize the OutlineService.

        Args:
            pdf_processor: The PDF processor implementation (injected dependency)
        """
        self.pdf_processor = pdf_processor

    def execute(self, job: Job) -> Job:
        """
        Execute the outline operation for a given job.

        This method orchestrates the complete outline workflow:
        1. Validate job is in PENDING state
        2. Start the job (transition to RUNNING)
        3. Generate output path if not provided
        4. Call PDF processor to perform outline conversion
        5. Complete or fail the job based on processor result

        Args:
            job: The job to execute

        Returns:
            The job after execution (with updated status)

        Raises:
            ValueError: If job is not in PENDING state
        """
        # Validate job state
        if job.status != JobStatus.PENDING:
            raise ValueError(
                f"Cannot execute job in {job.status.value} state. "
                "Job must be in PENDING state."
            )

        # Start the job (PENDING → RUNNING)
        job.start()

        try:
            # Generate output path if not provided
            output_path = job.output_path
            if output_path is None:
                output_path = self._generate_output_path(job.input_path)

            # Call PDF processor to perform the outline operation
            result = self.pdf_processor.process_outline(
                input_path=job.input_path,
                output_path=output_path
            )

            # Handle result
            if isinstance(result, Success):
                # Success: complete the job
                job.complete(output_path=result.value)
            else:  # isinstance(result, Failure)
                # Failure: mark job as failed
                job.fail(error_message=result.error)

        except Exception as e:
            # Handle unexpected exceptions
            job.fail(error_message=f"Unexpected error: {str(e)}")

        return job

    def _generate_output_path(self, input_path: Path) -> Path:
        """
        Generate an output path based on the input path.

        Appends "_outlined" to the filename before the extension.

        Args:
            input_path: The input PDF path

        Returns:
            Generated output path

        Example:
            input.pdf → input_outlined.pdf
            /path/to/file.pdf → /path/to/file_outlined.pdf
        """
        stem = input_path.stem  # filename without extension
        suffix = input_path.suffix  # .pdf
        parent = input_path.parent  # directory

        output_filename = f"{stem}_outlined{suffix}"
        return parent / output_filename
