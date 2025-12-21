"""
Tests for OutlinePDFUseCase.

Following TDD methodology, these tests define the expected behavior
of the use case that coordinates the outline operation.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, MagicMock
from src.domain.models.job import Job, Operation, JobStatus


class TestOutlinePDFUseCase:
    """Test OutlinePDFUseCase behavior."""

    def test_use_case_requires_dependencies(self):
        """OutlinePDFUseCase should require service and repository dependencies."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase

        # Create mocks
        mock_service = Mock()
        mock_repository = Mock()

        # Should be able to create use case with dependencies
        use_case = OutlinePDFUseCase(
            outline_service=mock_service,
            job_repository=mock_repository
        )

        assert use_case is not None
        assert use_case.outline_service == mock_service
        assert use_case.job_repository == mock_repository

    def test_execute_creates_job_from_request(self):
        """Execute should create a Job from OutlineRequest."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest

        # Arrange
        mock_service = Mock()
        mock_service.execute.return_value = Mock(
            status=JobStatus.COMPLETED,
            id="test-id",
            output_path=Path("output.pdf"),
            error_message=None
        )
        mock_repository = Mock()

        use_case = OutlinePDFUseCase(mock_service, mock_repository)
        request = OutlineRequest(input_path="input.pdf")

        # Act
        use_case.execute(request)

        # Assert - service should have been called with a Job
        mock_service.execute.assert_called_once()
        job_arg = mock_service.execute.call_args[0][0]
        assert isinstance(job_arg, Job)
        assert job_arg.operation == Operation.OUTLINE
        assert job_arg.input_path == Path("input.pdf")

    def test_execute_saves_job_to_repository(self):
        """Execute should save the job to the repository."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest

        # Arrange
        completed_job = Mock(
            status=JobStatus.COMPLETED,
            id="test-id",
            output_path=Path("output.pdf"),
            error_message=None
        )
        mock_service = Mock()
        mock_service.execute.return_value = completed_job
        mock_repository = Mock()

        use_case = OutlinePDFUseCase(mock_service, mock_repository)
        request = OutlineRequest(input_path="input.pdf")

        # Act
        use_case.execute(request)

        # Assert
        mock_repository.save.assert_called_once_with(completed_job)

    def test_execute_returns_success_response_on_completion(self):
        """Execute should return success OutlineResponse when job completes."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest, OutlineResponse

        # Arrange
        output_path = Path("output.pdf")
        completed_job = Mock(
            status=JobStatus.COMPLETED,
            id="job-123",
            output_path=output_path,
            error_message=None
        )
        mock_service = Mock()
        mock_service.execute.return_value = completed_job
        mock_repository = Mock()

        use_case = OutlinePDFUseCase(mock_service, mock_repository)
        request = OutlineRequest(input_path="input.pdf")

        # Act
        response = use_case.execute(request)

        # Assert
        assert isinstance(response, OutlineResponse)
        assert response.success is True
        assert response.job_id == "job-123"
        assert response.output_path == output_path
        assert response.error_message is None

    def test_execute_returns_failure_response_on_job_failure(self):
        """Execute should return failure OutlineResponse when job fails."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest, OutlineResponse

        # Arrange
        error_msg = "Ghostscript failed"
        failed_job = Mock(
            status=JobStatus.FAILED,
            id="job-456",
            output_path=None,
            error_message=error_msg
        )
        mock_service = Mock()
        mock_service.execute.return_value = failed_job
        mock_repository = Mock()

        use_case = OutlinePDFUseCase(mock_service, mock_repository)
        request = OutlineRequest(input_path="input.pdf")

        # Act
        response = use_case.execute(request)

        # Assert
        assert isinstance(response, OutlineResponse)
        assert response.success is False
        assert response.job_id == "job-456"
        assert response.output_path is None
        assert response.error_message == error_msg

    def test_execute_passes_output_path_from_request_to_job(self):
        """Execute should pass output_path from request to job if provided."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest

        # Arrange
        mock_service = Mock()
        mock_service.execute.return_value = Mock(
            status=JobStatus.COMPLETED,
            id="test-id",
            output_path=Path("custom_output.pdf"),
            error_message=None
        )
        mock_repository = Mock()

        use_case = OutlinePDFUseCase(mock_service, mock_repository)
        request = OutlineRequest(
            input_path="input.pdf",
            output_path="custom_output.pdf"
        )

        # Act
        use_case.execute(request)

        # Assert
        job_arg = mock_service.execute.call_args[0][0]
        assert job_arg.output_path == Path("custom_output.pdf")

    def test_execute_handles_service_exceptions(self):
        """Execute should handle exceptions from service gracefully."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest, OutlineResponse

        # Arrange
        mock_service = Mock()
        mock_service.execute.side_effect = Exception("Unexpected error")
        mock_repository = Mock()

        use_case = OutlinePDFUseCase(mock_service, mock_repository)
        request = OutlineRequest(input_path="input.pdf")

        # Act
        response = use_case.execute(request)

        # Assert
        assert isinstance(response, OutlineResponse)
        assert response.success is False
        assert "Unexpected error" in response.error_message


class TestOutlinePDFUseCaseIntegration:
    """Integration-style tests with real repository."""

    def test_successful_outline_workflow_with_real_repository(self):
        """Test complete workflow with real InMemoryJobRepository."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest
        from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

        # Arrange
        completed_job = Mock(
            status=JobStatus.COMPLETED,
            id="job-789",
            output_path=Path("output.pdf"),
            error_message=None
        )
        mock_service = Mock()
        mock_service.execute.return_value = completed_job

        repository = InMemoryJobRepository()  # Real repository
        use_case = OutlinePDFUseCase(mock_service, repository)
        request = OutlineRequest(input_path="test.pdf")

        # Act
        response = use_case.execute(request)

        # Assert
        assert response.success is True
        assert response.job_id == "job-789"

        # Verify job was saved in repository
        saved_job = repository.find_by_id("job-789")
        assert saved_job == completed_job

    def test_multiple_jobs_are_tracked_in_repository(self):
        """Test that multiple jobs are properly tracked."""
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest
        from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

        # Arrange
        repository = InMemoryJobRepository()

        def create_mock_job(job_id):
            return Mock(
                status=JobStatus.COMPLETED,
                id=job_id,
                output_path=Path(f"output_{job_id}.pdf"),
                error_message=None
            )

        mock_service = Mock()
        mock_service.execute.side_effect = [
            create_mock_job("job-1"),
            create_mock_job("job-2"),
            create_mock_job("job-3")
        ]

        use_case = OutlinePDFUseCase(mock_service, repository)

        # Act - Execute multiple requests
        use_case.execute(OutlineRequest("input1.pdf"))
        use_case.execute(OutlineRequest("input2.pdf"))
        use_case.execute(OutlineRequest("input3.pdf"))

        # Assert
        all_jobs = repository.find_all()
        assert len(all_jobs) == 3
        assert set(job.id for job in all_jobs) == {"job-1", "job-2", "job-3"}
