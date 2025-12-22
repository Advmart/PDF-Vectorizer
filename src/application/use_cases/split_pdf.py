"""
SplitPDF Use Case - Application layer.

Coordinates the split PDF operation between presentation and domain layers.
"""

from src.domain.models.job import Job, Operation
from src.domain.services.split_service import SplitService
from src.domain.ports.job_repository import JobRepository
from src.application.dto.split_dto import SplitRequest, SplitResponse


class SplitPDFUseCase:
    """
    Application use case for splitting PDF into individual pages.

    Coordinates between GUI requests and domain services,
    handling DTO transformations and job management.
    """

    def __init__(self, split_service: SplitService, job_repository: JobRepository):
        """
        Initialize SplitPDFUseCase.

        Args:
            split_service: Domain service for split operations
            job_repository: Repository for job persistence
        """
        self.split_service = split_service
        self.job_repository = job_repository

    def execute(self, request: SplitRequest) -> SplitResponse:
        """
        Execute split PDF operation.

        Args:
            request: Split request DTO with input path

        Returns:
            SplitResponse with job status and output directory
        """
        # Create job
        job = Job(
            operation=Operation.SPLIT,
            input_path=request.input_path,
            output_path=request.output_dir  # For split, this is the output directory
        )

        # Execute through service
        completed_job = self.split_service.execute(job)

        # Save job
        self.job_repository.save(completed_job)

        # Determine page count (if available)
        # For now, we don't track individual page paths in the job
        page_count = 0  # Could be enhanced to track this

        # Map to response DTO
        return SplitResponse(
            job_id=completed_job.id,
            status=completed_job.status,
            output_dir=completed_job.output_path,
            page_count=page_count,
            error_message=completed_job.error_message
        )
