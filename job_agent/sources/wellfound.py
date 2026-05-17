import json
import urllib.parse

import requests
from bs4 import BeautifulSoup

from job_agent.models import Job
from job_agent.sources.base import JobSource, JobSourceError


WELLFOUND_BASE_URL = "https://wellfound.com"
HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
}


class WellfoundSource(JobSource):
    name = "wellfound"

    def search(self, title: str, limit: int) -> list[Job]:
        response = requests.get(
            _build_search_url(title),
            headers=HEADERS,
            timeout=30,
        )

        if response.status_code == 403:
            raise JobSourceError(
                "Wellfound blocked the non-browser request with a JS/ad-blocker challenge. "
                "Use browser automation for live Wellfound scraping."
            )

        response.raise_for_status()
        return parse_wellfound_jobs(response.text, limit)


def parse_wellfound_jobs(html: str, limit: int) -> list[Job]:
    jobs = _parse_json_ld_jobs(html, limit)
    if jobs:
        return jobs[:limit]

    return _parse_html_jobs(html, limit)


def _parse_json_ld_jobs(html: str, limit: int) -> list[Job]:
    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    for script in soup.find_all("script", type="application/ld+json"):
        payload = _load_json(script.string)
        for item in _walk_json(payload):
            if not isinstance(item, dict):
                continue
            item_type = item.get("@type")
            if item_type != "JobPosting" and item_type != ["JobPosting"]:
                continue

            title = _clean(item.get("title"))
            company = _organization_name(item.get("hiringOrganization"))
            location = _location_name(item.get("jobLocation"))
            link = _absolute_url(_clean(item.get("url")))

            if title and link:
                jobs.append(Job(title, company, location, link))
                if len(jobs) >= limit:
                    break

    return jobs


def _parse_html_jobs(html: str, limit: int) -> list[Job]:
    soup = BeautifulSoup(html, "html.parser")
    jobs = []
    seen_links = set()

    for title_link in soup.select('a[href*="/jobs/"]'):
        link = _absolute_url(_clean(title_link.get("href")))
        title = _clean(title_link.get_text(" ", strip=True))
        if not title or not link or link in seen_links:
            continue

        card = _nearest_card(title_link)
        company = _company_from_card(card)
        location = _location_from_card(card)

        jobs.append(Job(title, company, location, link))
        seen_links.add(link)
        if len(jobs) >= limit:
            break

    return jobs


def _build_search_url(title: str) -> str:
    query = urllib.parse.urlencode({"q": title})
    return f"{WELLFOUND_BASE_URL}/jobs?{query}"


def _nearest_card(element):
    current = element
    for _ in range(5):
        if not current:
            break
        current = current.parent
        if current and current.name in {"article", "li", "section", "div"}:
            text = current.get_text(" ", strip=True)
            if len(text) > len(_clean(element.get_text(" ", strip=True))):
                return current
    return element.parent


def _company_from_card(card) -> str:
    if not card:
        return ""

    company_link = card.select_one('a[href*="/company/"], a[href*="/companies/"]')
    if company_link:
        return _clean(company_link.get_text(" ", strip=True))

    company_node = card.select_one(
        '[data-test*="company" i], [data-testid*="company" i], [class*="company" i]'
    )
    if company_node:
        return _clean(company_node.get_text(" ", strip=True))

    return ""


def _location_from_card(card) -> str:
    if not card:
        return ""

    location_node = card.select_one(
        '[data-test*="location" i], [data-testid*="location" i], [class*="location" i]'
    )
    if location_node:
        return _clean(location_node.get_text(" ", strip=True))

    return ""


def _load_json(value: object):
    if not value:
        return None
    try:
        return json.loads(str(value))
    except json.JSONDecodeError:
        return None


def _walk_json(value: object):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk_json(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_json(child)


def _organization_name(value: object) -> str:
    if isinstance(value, dict):
        return _clean(value.get("name"))
    return _clean(value)


def _location_name(value: object) -> str:
    if isinstance(value, list):
        return ", ".join(filter(None, (_location_name(item) for item in value)))
    if isinstance(value, dict):
        address = value.get("address")
        if isinstance(address, dict):
            parts = [
                _clean(address.get("addressLocality")),
                _clean(address.get("addressRegion")),
                _clean(address.get("addressCountry")),
            ]
            return ", ".join(part for part in parts if part)
        return _clean(value.get("name"))
    return _clean(value)


def _absolute_url(value: str) -> str:
    if not value:
        return ""
    return urllib.parse.urljoin(WELLFOUND_BASE_URL, value)


def _clean(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()
