"""
MergePDF Use Case - Application layer.

Coordinates the merge PDF operation between presentation and domain layers.
"""

from src.domain.models.job import Job, Operation
from src.domain.services.merge_service import MergeService
from src.domain.ports.job_repository import JobRepository
from src.application.dto.merge_dto import MergeRequest, MergeResponse


class MergePDFUseCase:
    """
    Application use case for merging multiple PDFs.

    Coordinates between GUI requests and domain services,
    handling DTO transformations and job management.
    """

    def __init__(self, merge_service: MergeService, job_repository: JobRepository):
        """
        Initialize MergePDFUseCase.

        Args:
            merge_service: Domain service for merge operations
            job_repository: Repository for job persistence
        """
        self.merge_service = merge_service
        self.job_repository = job_repository

    def execute(self, request: MergeRequest) -> MergeResponse:
        """
        Execute merge PDF operation.

        Args:
            request: Merge request DTO with input paths

        Returns:
            MergeResponse with job status and output path
        """
        # Validate request
        if not request.input_paths or len(request.input_paths) < 2:
            return MergeResponse(
                job_id="",
                status=None,
                error_message="At least 2 PDFs are required for merging"
            )

        # Create job
        job = Job(
            operation=Operation.MERGE,
            input_path=request.input_paths[0],  # First file
            additional_inputs=request.input_paths[1:],  # Rest of files
            output_path=request.output_path
        )

        # Execute through service
        completed_job = self.merge_service.execute(job)

        # Save job
        self.job_repository.save(completed_job)

        # Map to response DTO
        return MergeResponse(
            job_id=completed_job.id,
            status=completed_job.status,
            output_path=completed_job.output_path,
            error_message=completed_job.error_message
        )
