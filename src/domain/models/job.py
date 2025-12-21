"""
Job domain model.

This module defines the Job entity that represents a PDF processing task
according to the formal specification in prompt.qmd.

Implements state machine for job lifecycle:
- PENDING → RUNNING → COMPLETED
- PENDING → RUNNING → FAILED

Axioms:
- A10: ∀j: runsOn(j) = App (all jobs run in the application)
- A11: ∀j: (op(j)=Outline → engine(j)=Ghostscript)
"""

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Union, Optional, List
import uuid


class JobStatus(Enum):
    """
    Job execution status.

    Represents σ(j,t) from the formal specification.
    """
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Operation(Enum):
    """
    PDF processing operations.

    Supports:
    - OUTLINE: Convert fonts to vector curves (A7, A8)
    - MERGE: Combine multiple PDFs into one
    - SPLIT: Separate PDF into individual pages
    - REORDER: Rearrange pages within a PDF
    """
    OUTLINE = "outline"
    MERGE = "merge"
    SPLIT = "split"
    REORDER = "reorder"


@dataclass
class Job:
    """
    Job domain entity representing a PDF processing task.

    This is the core domain object for managing PDF processing operations.
    Implements a state machine for job lifecycle management.

    Attributes:
        id: Unique identifier for the job
        operation: The operation to perform (e.g., OUTLINE, MERGE, SPLIT, REORDER)
        status: Current status of the job
        input_path: Path to the input PDF file (or first file for MERGE)
        output_path: Path to the output PDF file (set on completion)
        additional_inputs: List of additional input files (for MERGE operation)
        page_order: List of page numbers for reordering (for REORDER operation)
        created_at: Timestamp when the job was created
        updated_at: Timestamp when the job was last updated
        error_message: Error message if job failed
    """
    operation: Operation
    input_path: Path
    output_path: Optional[Path] = None
    additional_inputs: Optional[List[Path]] = None
    page_order: Optional[List[int]] = None
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: JobStatus = JobStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    error_message: Optional[str] = None

    def __init__(
        self,
        operation: Operation,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
        additional_inputs: Optional[List[Union[str, Path]]] = None,
        page_order: Optional[List[int]] = None,
        **kwargs
    ):
        """
        Initialize a Job.

        Args:
            operation: The operation to perform
            input_path: Path to input PDF (string or Path)
            output_path: Optional path to output PDF (string or Path)
            additional_inputs: Optional list of additional input PDFs (for MERGE)
            page_order: Optional list of page numbers (for REORDER)
            **kwargs: Additional optional fields
        """
        # Convert paths to Path objects
        if isinstance(input_path, str):
            input_path = Path(input_path)
        if isinstance(output_path, str):
            output_path = Path(output_path)

        # Convert additional_inputs to Path objects
        if additional_inputs:
            additional_inputs = [
                Path(p) if isinstance(p, str) else p
                for p in additional_inputs
            ]

        # Initialize fields
        self.operation = operation
        self.input_path = input_path
        self.output_path = output_path
        self.additional_inputs = additional_inputs
        self.page_order = page_order
        self.id = kwargs.get('id', str(uuid.uuid4()))
        self.status = kwargs.get('status', JobStatus.PENDING)
        self.created_at = kwargs.get('created_at', datetime.now())
        self.updated_at = kwargs.get('updated_at', datetime.now())
        self.error_message = kwargs.get('error_message', None)

    def start(self) -> None:
        """
        Transition job from PENDING to RUNNING.

        Raises:
            ValueError: If job is not in PENDING status
        """
        if self.status != JobStatus.PENDING:
            raise ValueError(
                f"Cannot start job in {self.status.value} status. "
                "Job must be in PENDING status."
            )

        self.status = JobStatus.RUNNING
        self.updated_at = datetime.now()

    def complete(self, output_path: Union[str, Path]) -> None:
        """
        Transition job from RUNNING to COMPLETED.

        Args:
            output_path: Path to the output PDF file

        Raises:
            ValueError: If job is not in RUNNING status
        """
        if self.status != JobStatus.RUNNING:
            raise ValueError(
                f"Cannot complete job in {self.status.value} status. "
                "Job must be in RUNNING status."
            )

        if isinstance(output_path, str):
            output_path = Path(output_path)

        self.output_path = output_path
        self.status = JobStatus.COMPLETED
        self.updated_at = datetime.now()

    def fail(self, error_message: str) -> None:
        """
        Transition job from RUNNING to FAILED.

        Args:
            error_message: Description of the error

        Raises:
            ValueError: If job is not in RUNNING status
        """
        if self.status != JobStatus.RUNNING:
            raise ValueError(
                f"Cannot fail job in {self.status.value} status. "
                "Job must be in RUNNING status."
            )

        self.error_message = error_message
        self.status = JobStatus.FAILED
        self.updated_at = datetime.now()

    def __repr__(self) -> str:
        """String representation of the Job."""
        return (
            f"Job(id={self.id}, operation={self.operation.value}, "
            f"status={self.status.value})"
        )
