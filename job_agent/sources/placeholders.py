from job_agent.models import Job
from job_agent.sources.base import JobSource


class NotImplementedJobSource(JobSource):
    def __init__(self, name: str) -> None:
        self.name = name

    def search(self, title: str, limit: int) -> list[Job]:
        raise NotImplementedError(
            f"{self.name} scraping is not implemented yet. "
            "Remote OK is available in the first prototype."
        )

