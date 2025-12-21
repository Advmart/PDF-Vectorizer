"""
Tests for Job domain model.

Following TDD methodology, these tests define the expected behavior
of the Job model and its state machine according to the formal
specification (prompt.qmd).
"""

import pytest
from datetime import datetime
from pathlib import Path


class TestJobStatus:
    """Test JobStatus enum."""

    def test_job_status_enum_values(self):
        """Should have all required status values."""
        from src.domain.models.job import JobStatus

        assert hasattr(JobStatus, 'PENDING')
        assert hasattr(JobStatus, 'RUNNING')
        assert hasattr(JobStatus, 'COMPLETED')
        assert hasattr(JobStatus, 'FAILED')

    def test_job_status_values_are_unique(self):
        """Each status should have a unique value."""
        from src.domain.models.job import JobStatus

        statuses = [JobStatus.PENDING, JobStatus.RUNNING,
                   JobStatus.COMPLETED, JobStatus.FAILED]
        values = [status.value for status in statuses]

        assert len(values) == len(set(values))


class TestOperation:
    """Test Operation enum."""

    def test_operation_enum_has_outline(self):
        """Should have OUTLINE operation."""
        from src.domain.models.job import Operation

        assert hasattr(Operation, 'OUTLINE')

    def test_operation_outline_value(self):
        """OUTLINE should have a meaningful value."""
        from src.domain.models.job import Operation

        assert Operation.OUTLINE.value == "outline"


class TestJob:
    """Test Job domain entity."""

    def test_create_job_with_minimal_params(self):
        """Should create Job with minimal required parameters."""
        from src.domain.models.job import Job, Operation

        job = Job(
            operation=Operation.OUTLINE,
            input_path=Path("input.pdf")
        )

        assert job.operation == Operation.OUTLINE
        assert job.input_path == Path("input.pdf")
        assert job.id is not None  # Should have an ID
        assert job.status is not None  # Should have a status

    def test_job_default_status_is_pending(self):
        """New Job should default to PENDING status."""
        from src.domain.models.job import Job, Operation, JobStatus

        job = Job(
            operation=Operation.OUTLINE,
            input_path="input.pdf"
        )

        assert job.status == JobStatus.PENDING

    def test_job_accepts_output_path(self):
        """Job should accept optional output path."""
        from src.domain.models.job import Job, Operation

        job = Job(
            operation=Operation.OUTLINE,
            input_path="input.pdf",
            output_path="output.pdf"
        )

        assert job.output_path == Path("output.pdf")

    def test_job_has_timestamps(self):
        """Job should have created_at and updated_at timestamps."""
        from src.domain.models.job import Job, Operation

        before = datetime.now()
        job = Job(
            operation=Operation.OUTLINE,
            input_path="input.pdf"
        )
        after = datetime.now()

        assert before <= job.created_at <= after
        assert before <= job.updated_at <= after

    def test_job_generates_unique_ids(self):
        """Each Job should have a unique ID."""
        from src.domain.models.job import Job, Operation

        job1 = Job(operation=Operation.OUTLINE, input_path="test1.pdf")
        job2 = Job(operation=Operation.OUTLINE, input_path="test2.pdf")

        assert job1.id != job2.id

    def test_job_string_representation(self):
        """Job should have useful string representation."""
        from src.domain.models.job import Job, Operation

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        repr_str = repr(job)

        assert "Job" in repr_str
        assert job.id in repr_str or str(job.id) in repr_str


class TestJobStateMachine:
    """Test Job state transitions (state machine)."""

    def test_job_can_transition_from_pending_to_running(self):
        """Should allow PENDING → RUNNING transition."""
        from src.domain.models.job import Job, Operation, JobStatus

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        assert job.status == JobStatus.PENDING

        job.start()

        assert job.status == JobStatus.RUNNING

    def test_job_can_transition_from_running_to_completed(self):
        """Should allow RUNNING → COMPLETED transition."""
        from src.domain.models.job import Job, Operation, JobStatus

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        job.start()  # PENDING → RUNNING
        assert job.status == JobStatus.RUNNING

        job.complete(output_path="output.pdf")

        assert job.status == JobStatus.COMPLETED
        assert job.output_path == Path("output.pdf")

    def test_job_can_transition_from_running_to_failed(self):
        """Should allow RUNNING → FAILED transition."""
        from src.domain.models.job import Job, Operation, JobStatus

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        job.start()
        assert job.status == JobStatus.RUNNING

        job.fail(error_message="Something went wrong")

        assert job.status == JobStatus.FAILED
        assert job.error_message == "Something went wrong"

    def test_cannot_start_job_that_is_not_pending(self):
        """Should not allow starting a job that is already running or completed."""
        from src.domain.models.job import Job, Operation, JobStatus

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        job.start()  # Now RUNNING

        with pytest.raises(ValueError, match="Cannot start"):
            job.start()  # Try to start again

    def test_cannot_complete_job_that_is_not_running(self):
        """Should not allow completing a job that is not running."""
        from src.domain.models.job import Job, Operation, JobStatus

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        # Still PENDING

        with pytest.raises(ValueError, match="Cannot complete"):
            job.complete(output_path="output.pdf")

    def test_cannot_fail_job_that_is_not_running(self):
        """Should not allow failing a job that is not running."""
        from src.domain.models.job import Job, Operation

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        # Still PENDING

        with pytest.raises(ValueError, match="Cannot fail"):
            job.fail(error_message="Error")

    def test_state_transitions_update_timestamp(self):
        """State transitions should update the updated_at timestamp."""
        from src.domain.models.job import Job, Operation
        import time

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        initial_updated_at = job.updated_at

        time.sleep(0.01)  # Small delay
        job.start()

        assert job.updated_at > initial_updated_at


class TestJobValidation:
    """Test Job validation rules."""

    def test_job_requires_operation(self):
        """Job must have an operation."""
        from src.domain.models.job import Job

        with pytest.raises(TypeError):
            Job(input_path="test.pdf")  # Missing operation

    def test_job_requires_input_path(self):
        """Job must have an input path."""
        from src.domain.models.job import Job, Operation

        with pytest.raises(TypeError):
            Job(operation=Operation.OUTLINE)  # Missing input_path

    def test_job_accepts_string_or_path_for_input(self):
        """Job should accept both string and Path for input_path."""
        from src.domain.models.job import Job, Operation

        job1 = Job(operation=Operation.OUTLINE, input_path="test.pdf")
        assert isinstance(job1.input_path, Path)

        job2 = Job(operation=Operation.OUTLINE, input_path=Path("test.pdf"))
        assert isinstance(job2.input_path, Path)

    def test_job_accepts_string_or_path_for_output(self):
        """Job should accept both string and Path for output_path."""
        from src.domain.models.job import Job, Operation

        job1 = Job(
            operation=Operation.OUTLINE,
            input_path="input.pdf",
            output_path="output.pdf"
        )
        assert isinstance(job1.output_path, Path)

        job2 = Job(
            operation=Operation.OUTLINE,
            input_path="input.pdf",
            output_path=Path("output.pdf")
        )
        assert isinstance(job2.output_path, Path)


class TestJobAxiomRelation:
    """
    Test Job in relation to formal axioms.

    Axiom A10: ∀j: runsOn(j) = App
    Axiom A11: ∀j: (op(j)=Outline → engine(j)=Ghostscript)
    """

    def test_job_with_outline_operation(self):
        """Job with OUTLINE operation represents Axiom A11."""
        from src.domain.models.job import Job, Operation

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")

        # This job should be processed by Ghostscript (validated at service level)
        assert job.operation == Operation.OUTLINE

    def test_job_lifecycle_matches_specification(self):
        """
        Job should follow the lifecycle:
        σ(j,t) ∈ {Pending, Running, Completed, Failed}
        """
        from src.domain.models.job import Job, Operation, JobStatus

        job = Job(operation=Operation.OUTLINE, input_path="test.pdf")

        # State transitions as per specification
        assert job.status == JobStatus.PENDING  # Initial state

        job.start()
        assert job.status == JobStatus.RUNNING  # Processing

        job.complete(output_path="out.pdf")
        assert job.status == JobStatus.COMPLETED  # Success
