from abc import ABC, abstractmethod

from job_agent.models import Job


class JobSourceError(Exception):
    """Raised when a job source cannot be fetched or parsed."""


class JobSource(ABC):
    name: str

    @abstractmethod
    def search(self, title: str, limit: int) -> list[Job]:
        """Return jobs matching the target title."""
