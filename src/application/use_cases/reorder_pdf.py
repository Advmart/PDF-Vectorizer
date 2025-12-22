"""
ReorderPDF Use Case - Application layer.

Coordinates the reorder PDF operation between presentation and domain layers.
"""

from src.domain.models.job import Job, Operation
from src.domain.services.reorder_service import ReorderService
from src.domain.ports.job_repository import JobRepository
from src.application.dto.reorder_dto import ReorderRequest, ReorderResponse


class ReorderPDFUseCase:
    """
    Application use case for reordering PDF pages.

    Coordinates between GUI requests and domain services,
    handling DTO transformations and job management.
    """

    def __init__(self, reorder_service: ReorderService, job_repository: JobRepository):
        """
        Initialize ReorderPDFUseCase.

        Args:
            reorder_service: Domain service for reorder operations
            job_repository: Repository for job persistence
        """
        self.reorder_service = reorder_service
        self.job_repository = job_repository

    def execute(self, request: ReorderRequest) -> ReorderResponse:
        """
        Execute reorder PDF operation.

        Args:
            request: Reorder request DTO with input path and page order

        Returns:
            ReorderResponse with job status and output path
        """
        # Validate request
        if not request.page_order:
            return ReorderResponse(
                job_id="",
                status=None,
                error_message="Page order is required for reorder operation"
            )

        # Create job
        job = Job(
            operation=Operation.REORDER,
            input_path=request.input_path,
            output_path=request.output_path,
            page_order=request.page_order
        )

        # Execute through service
        completed_job = self.reorder_service.execute(job)

        # Save job
        self.job_repository.save(completed_job)

        # Map to response DTO
        return ReorderResponse(
            job_id=completed_job.id,
            status=completed_job.status,
            output_path=completed_job.output_path,
            error_message=completed_job.error_message
        )
