from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    title: str
    company: str
    location: str
    link: str

    def as_row(self) -> dict[str, str]:
        return {
            "job_title": self.title,
            "company_name": self.company,
            "job_location": self.location,
            "link": self.link,
        }

