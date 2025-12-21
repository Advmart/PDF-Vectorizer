"""
Tests for OutlineService domain service.

Following TDD methodology, these tests define the expected behavior
of the OutlineService which orchestrates the Outline operation.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, MagicMock
from src.domain.models.job import Job, Operation, JobStatus
from src.domain.models.result import success, failure


class TestOutlineService:
    """Test OutlineService behavior."""

    def test_outline_service_requires_pdf_processor(self):
        """OutlineService should require a PDFProcessor dependency."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Create a mock processor
        mock_processor = Mock(spec=PDFProcessor)

        # Should be able to create service with processor
        service = OutlineService(pdf_processor=mock_processor)

        assert service is not None
        assert service.pdf_processor == mock_processor

    def test_execute_outline_starts_job(self):
        """Execute should transition job from PENDING to RUNNING."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        mock_processor.process_outline.return_value = success(Path("output.pdf"))

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(operation=Operation.OUTLINE, input_path="input.pdf")

        assert job.status == JobStatus.PENDING

        # Act
        service.execute(job)

        # Assert - job should have been started (even if briefly)
        # After execution, it should be COMPLETED if successful
        assert job.status == JobStatus.COMPLETED

    def test_execute_outline_calls_processor_with_correct_paths(self):
        """Execute should call PDFProcessor with correct input/output paths."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        mock_processor.process_outline.return_value = success(Path("output.pdf"))

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(
            operation=Operation.OUTLINE,
            input_path="input.pdf",
            output_path="output.pdf"
        )

        # Act
        service.execute(job)

        # Assert
        mock_processor.process_outline.assert_called_once_with(
            input_path=Path("input.pdf"),
            output_path=Path("output.pdf")
        )

    def test_execute_outline_generates_output_path_if_not_provided(self):
        """Execute should generate output path if not provided in job."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        mock_processor.process_outline.return_value = success(Path("output.pdf"))

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(
            operation=Operation.OUTLINE,
            input_path="input.pdf"
            # No output_path provided
        )

        # Act
        service.execute(job)

        # Assert
        mock_processor.process_outline.assert_called_once()
        call_kwargs = mock_processor.process_outline.call_args[1]
        assert call_kwargs['input_path'] == Path("input.pdf")
        assert call_kwargs['output_path'] is not None  # Should have generated an output path
        assert "outlined" in str(call_kwargs['output_path'])  # Should contain "outlined"

    def test_execute_outline_completes_job_on_success(self):
        """Execute should transition job to COMPLETED on success."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        output_path = Path("output.pdf")
        mock_processor.process_outline.return_value = success(output_path)

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(operation=Operation.OUTLINE, input_path="input.pdf")

        # Act
        service.execute(job)

        # Assert
        assert job.status == JobStatus.COMPLETED
        assert job.output_path == output_path

    def test_execute_outline_fails_job_on_processor_failure(self):
        """Execute should transition job to FAILED on processor failure."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        error_message = "Ghostscript failed"
        mock_processor.process_outline.return_value = failure(error_message)

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(operation=Operation.OUTLINE, input_path="input.pdf")

        # Act
        service.execute(job)

        # Assert
        assert job.status == JobStatus.FAILED
        assert job.error_message == error_message

    def test_execute_outline_fails_job_on_processor_exception(self):
        """Execute should handle exceptions from processor gracefully."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        mock_processor.process_outline.side_effect = Exception("Unexpected error")

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(operation=Operation.OUTLINE, input_path="input.pdf")

        # Act
        service.execute(job)

        # Assert
        assert job.status == JobStatus.FAILED
        assert "Unexpected error" in job.error_message

    def test_execute_outline_returns_job(self):
        """Execute should return the job after processing."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        mock_processor.process_outline.return_value = success(Path("output.pdf"))

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(operation=Operation.OUTLINE, input_path="input.pdf")

        # Act
        result_job = service.execute(job)

        # Assert
        assert result_job is job  # Should return the same job instance
        assert result_job.status == JobStatus.COMPLETED

    def test_execute_only_accepts_outline_operation(self):
        """Execute should only process jobs with OUTLINE operation."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        service = OutlineService(pdf_processor=mock_processor)

        # For now, we only have OUTLINE, but this tests the validation
        job = Job(operation=Operation.OUTLINE, input_path="input.pdf")

        # Act & Assert - should not raise
        service.execute(job)

        # If we add other operations in the future, this test should validate
        # that OutlineService rejects them

    def test_execute_validates_job_is_pending(self):
        """Execute should validate that job is in PENDING state."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        service = OutlineService(pdf_processor=mock_processor)

        job = Job(operation=Operation.OUTLINE, input_path="input.pdf")
        job.start()  # Manually start it

        # Act & Assert
        with pytest.raises(ValueError, match="PENDING"):
            service.execute(job)


class TestOutlineServiceIntegration:
    """Integration-style tests for OutlineService with realistic scenarios."""

    def test_successful_outline_workflow(self):
        """Test complete successful outline workflow."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        output_path = Path("output_outlined.pdf")
        mock_processor.process_outline.return_value = success(output_path)

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(
            operation=Operation.OUTLINE,
            input_path="canva_design.pdf",
            output_path="canva_outlined.pdf"
        )

        initial_status = job.status

        # Act
        result_job = service.execute(job)

        # Assert - Full workflow validation
        assert initial_status == JobStatus.PENDING
        assert result_job.status == JobStatus.COMPLETED
        assert result_job.output_path == output_path
        assert result_job.error_message is None

        # Verify processor was called correctly
        mock_processor.process_outline.assert_called_once_with(
            input_path=Path("canva_design.pdf"),
            output_path=Path("canva_outlined.pdf")
        )

    def test_failed_outline_workflow(self):
        """Test complete failed outline workflow."""
        from src.domain.services.outline_service import OutlineService
        from src.domain.ports.pdf_processor import PDFProcessor

        # Arrange
        mock_processor = Mock(spec=PDFProcessor)
        error = "PDF is corrupted or invalid"
        mock_processor.process_outline.return_value = failure(error)

        service = OutlineService(pdf_processor=mock_processor)
        job = Job(
            operation=Operation.OUTLINE,
            input_path="corrupted.pdf"
        )

        # Act
        result_job = service.execute(job)

        # Assert - Full failure workflow validation
        assert result_job.status == JobStatus.FAILED
        assert result_job.error_message == error
        assert result_job.output_path is None  # No output on failure
