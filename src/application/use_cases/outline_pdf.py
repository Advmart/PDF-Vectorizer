"""
Outline PDF Use Case.

Application layer use case that coordinates the outline operation.
This is the entry point for the outline feature from external layers (UI, API).
"""

from src.domain.models.job import Job, Operation, JobStatus
from src.domain.services.outline_service import OutlineService
from src.domain.ports.job_repository import JobRepository
from src.application.dto.outline_request import OutlineRequest, OutlineResponse


class OutlinePDFUseCase:
    """
    Use case for converting PDF fonts to curves (outline operation).

    This use case orchestrates:
    1. Creating a job from the request
    2. Executing the outline service
    3. Saving the job to the repository
    4. Returning an appropriate response

    Follows the Single Responsibility Principle: coordinates the operation
    without containing business logic (which lives in OutlineService).
    """

    def __init__(self, outline_service: OutlineService, job_repository: JobRepository):
        """
        Initialize the use case.

        Args:
            outline_service: Service that handles outline business logic
            job_repository: Repository for persisting jobs
        """
        self.outline_service = outline_service
        self.job_repository = job_repository

    def execute(self, request: OutlineRequest) -> OutlineResponse:
        """
        Execute the outline operation.

        This method coordinates the entire outline workflow:
        1. Create a job from the request
        2. Execute the job using the outline service
        3. Save the job to the repository
        4. Map the job result to a response DTO

        Args:
            request: OutlineRequest with input/output paths

        Returns:
            OutlineResponse indicating success or failure
        """
        try:
            # Create job from request
            job = Job(
                operation=Operation.OUTLINE,
                input_path=request.input_path,
                output_path=request.output_path
            )

            # Execute the outline operation
            completed_job = self.outline_service.execute(job)

            # Save the job
            self.job_repository.save(completed_job)

            # Map job to response
            if completed_job.status == JobStatus.COMPLETED:
                return OutlineResponse(
                    success=True,
                    job_id=completed_job.id,
                    output_path=completed_job.output_path,
                    error_message=None
                )
            else:  # FAILED
                return OutlineResponse(
                    success=False,
                    job_id=completed_job.id,
                    output_path=None,
                    error_message=completed_job.error_message
                )

        except Exception as e:
            # Handle unexpected exceptions
            return OutlineResponse(
                success=False,
                job_id="error",
                output_path=None,
                error_message=f"Unexpected error: {str(e)}"
            )
