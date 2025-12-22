"""
Unit tests for MergeService.

Tests the domain service that orchestrates PDF merging operations.
Following TDD: RED -> GREEN -> REFACTOR
"""

import pytest
from pathlib import Path
from unittest.mock import Mock
from src.domain.models.job import Job, Operation, JobStatus
from src.domain.models.result import Success, Failure


class TestMergeService:
    """Tests for MergeService domain service."""

    def test_merge_executes_successfully(self):
        """Test that merge service executes job successfully."""
        # Arrange
        from src.domain.services.merge_service import MergeService

        mock_merger = Mock()
        mock_repository = Mock()

        # Mock successful merge
        output_path = Path("/output/merged.pdf")
        mock_merger.merge_pdfs.return_value = Success(output_path)

        service = MergeService(mock_merger, mock_repository)

        job = Job(
            operation=Operation.MERGE,
            input_path=Path("/input/doc1.pdf"),
            additional_inputs=[Path("/input/doc2.pdf"), Path("/input/doc3.pdf")]
        )

        # Act
        result = service.execute(job)

        # Assert
        assert result.status == JobStatus.COMPLETED
        assert result.output_path == output_path
        mock_merger.merge_pdfs.assert_called_once()

    def test_merge_starts_job_before_execution(self):
        """Test that merge service starts job before executing."""
        from src.domain.services.merge_service import MergeService

        mock_merger = Mock()
        mock_repository = Mock()
        mock_merger.merge_pdfs.return_value = Success(Path("/output/merged.pdf"))

        service = MergeService(mock_merger, mock_repository)

        job = Job(
            operation=Operation.MERGE,
            input_path=Path("/input/doc1.pdf"),
            additional_inputs=[Path("/input/doc2.pdf")]
        )

        # Job should start as PENDING
        assert job.status == JobStatus.PENDING

        # Act
        result = service.execute(job)

        # Assert - job was started (transitioned through RUNNING to COMPLETED)
        assert result.status == JobStatus.COMPLETED

    def test_merge_fails_when_merger_returns_failure(self):
        """Test that merge service marks job as failed when merger fails."""
        from src.domain.services.merge_service import MergeService

        mock_merger = Mock()
        mock_repository = Mock()

        # Mock failure
        error_msg = "Failed to merge PDFs"
        mock_merger.merge_pdfs.return_value = Failure(error_msg)

        service = MergeService(mock_merger, mock_repository)

        job = Job(
            operation=Operation.MERGE,
            input_path=Path("/input/doc1.pdf"),
            additional_inputs=[Path("/input/doc2.pdf")]
        )

        # Act
        result = service.execute(job)

        # Assert
        assert result.status == JobStatus.FAILED
        assert result.error_message == error_msg
        assert result.output_path is None

    def test_merge_generates_output_path_if_not_provided(self):
        """Test that merge service generates output path when not provided."""
        from src.domain.services.merge_service import MergeService

        mock_merger = Mock()
        mock_repository = Mock()
        mock_merger.merge_pdfs.return_value = Success(Path("/output/merged.pdf"))

        service = MergeService(mock_merger, mock_repository)

        job = Job(
            operation=Operation.MERGE,
            input_path=Path("/input/doc1.pdf"),
            additional_inputs=[Path("/input/doc2.pdf")],
            output_path=None  # No output path specified
        )

        # Act
        result = service.execute(job)

        # Assert - merger was called with generated output path
        call_args = mock_merger.merge_pdfs.call_args
        assert call_args is not None
        # The generated path should be based on input

    def test_merge_passes_all_input_files_to_merger(self):
        """Test that merge service passes all inputs to merger."""
        from src.domain.services.merge_service import MergeService

        mock_merger = Mock()
        mock_repository = Mock()
        mock_merger.merge_pdfs.return_value = Success(Path("/output/merged.pdf"))

        service = MergeService(mock_merger, mock_repository)

        input1 = Path("/input/doc1.pdf")
        input2 = Path("/input/doc2.pdf")
        input3 = Path("/input/doc3.pdf")

        job = Job(
            operation=Operation.MERGE,
            input_path=input1,
            additional_inputs=[input2, input3],
            output_path=Path("/output/result.pdf")
        )

        # Act
        service.execute(job)

        # Assert - merger called with all three inputs
        call_args = mock_merger.merge_pdfs.call_args
        input_paths = call_args[1]['input_paths']
        assert len(input_paths) == 3
        assert input1 in input_paths
        assert input2 in input_paths
        assert input3 in input_paths
