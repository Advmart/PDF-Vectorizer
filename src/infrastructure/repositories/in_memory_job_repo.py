"""
In-memory implementation of JobRepository.

Simple in-memory storage for jobs, useful for development and testing.
For production, this could be replaced with a database implementation.
"""

from typing import Dict, Optional, List
from src.domain.models.job import Job
from src.domain.ports.job_repository import JobRepository


class InMemoryJobRepository(JobRepository):
    """
    In-memory implementation of JobRepository.

    Stores jobs in a dictionary for quick access.
    This is a simple implementation suitable for single-instance applications.
    """

    def __init__(self):
        """Initialize the repository with an empty storage."""
        self._storage: Dict[str, Job] = {}

    def save(self, job: Job) -> None:
        """
        Save or update a job.

        Args:
            job: The job to save
        """
        self._storage[job.id] = job

    def find_by_id(self, job_id: str) -> Optional[Job]:
        """
        Find a job by its ID.

        Args:
            job_id: The job ID to search for

        Returns:
            The job if found, None otherwise
        """
        return self._storage.get(job_id)

    def find_all(self) -> List[Job]:
        """
        Retrieve all jobs.

        Returns:
            List of all jobs
        """
        return list(self._storage.values())

    def delete(self, job_id: str) -> bool:
        """
        Delete a job by its ID.

        Args:
            job_id: The job ID to delete

        Returns:
            True if deleted, False if not found
        """
        if job_id in self._storage:
            del self._storage[job_id]
            return True
        return False

    def clear(self) -> None:
        """
        Clear all jobs from the repository.

        Useful for testing.
        """
        self._storage.clear()
