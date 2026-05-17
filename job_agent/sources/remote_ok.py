import json
import ssl
import urllib.parse
import urllib.request

import certifi

from job_agent.models import Job
from job_agent.sources.base import JobSource


REMOTE_OK_API_URL = "https://remoteok.com/api"
GENERIC_TITLE_TERMS = {
    "developer",
    "engineer",
    "manager",
    "specialist",
    "lead",
    "senior",
    "junior",
    "remote",
}


class RemoteOkSource(JobSource):
    name = "remote-ok"

    def search(self, title: str, limit: int) -> list[Job]:
        request = urllib.request.Request(
            REMOTE_OK_API_URL,
            headers={
                "Accept": "application/json",
                "User-Agent": "job-agent/0.1 (+local script)",
            },
        )

        context = ssl.create_default_context(cafile=certifi.where())
        with urllib.request.urlopen(request, timeout=30, context=context) as response:
            payload = json.loads(response.read().decode("utf-8"))

        search_terms = _tokenize(title)
        jobs = []

        for item in payload:
            if not isinstance(item, dict) or "position" not in item:
                continue

            job_title = _clean(item.get("position"))
            company = _clean(item.get("company"))
            location = _clean(item.get("location")) or "Remote"
            link = _clean(item.get("url")) or _remote_ok_job_url(item)

            if not job_title or not company or not link:
                continue
            searchable_text = " ".join(
                [
                    job_title,
                    _clean(item.get("description")),
                    _join_values(item.get("tags")),
                ]
            )
            if not _matches_search(searchable_text, search_terms):
                continue

            jobs.append(Job(job_title, company, location, link))
            if len(jobs) >= limit:
                break

        return jobs


def _tokenize(value: str) -> set[str]:
    return {
        token
        for token in value.lower().replace("-", " ").replace("_", " ").split()
        if token
    }


def _matches_search(searchable_text: str, search_terms: set[str]) -> bool:
    if not search_terms:
        return True

    available_terms = _tokenize(searchable_text)
    specific_terms = search_terms - GENERIC_TITLE_TERMS
    required_terms = specific_terms or search_terms
    return bool(required_terms.intersection(available_terms))


def _clean(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _join_values(value: object) -> str:
    if isinstance(value, list):
        return " ".join(_clean(item) for item in value)
    return _clean(value)


def _remote_ok_job_url(item: dict) -> str:
    slug = _clean(item.get("slug"))
    job_id = _clean(item.get("id"))
    if slug:
        return f"https://remoteok.com/remote-jobs/{urllib.parse.quote(slug)}"
    if job_id:
        return f"https://remoteok.com/remote-jobs/{urllib.parse.quote(job_id)}"
    return ""
