"""
Job Repository port (interface).

This module defines the port (interface) for Job persistence according to
hexagonal architecture. The domain layer defines what it needs for storing
and retrieving jobs.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
from src.domain.models.job import Job


class JobRepository(ABC):
    """
    Abstract interface for Job persistence.

    This port defines the contract for storing and retrieving jobs.
    Concrete implementations can use in-memory storage, databases, etc.
    """

    @abstractmethod
    def save(self, job: Job) -> None:
        """
        Save or update a job.

        Args:
            job: The job to save
        """
        pass

    @abstractmethod
    def find_by_id(self, job_id: str) -> Optional[Job]:
        """
        Find a job by its ID.

        Args:
            job_id: The job ID to search for

        Returns:
            The job if found, None otherwise
        """
        pass

    @abstractmethod
    def find_all(self) -> List[Job]:
        """
        Retrieve all jobs.

        Returns:
            List of all jobs
        """
        pass

    @abstractmethod
    def delete(self, job_id: str) -> bool:
        """
        Delete a job by its ID.

        Args:
            job_id: The job ID to delete

        Returns:
            True if deleted, False if not found
        """
        pass
