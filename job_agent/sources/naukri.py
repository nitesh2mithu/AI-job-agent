import re
import urllib.parse
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from job_agent.models import Job
from job_agent.sources.base import JobSource, JobSourceError


NAUKRI_BASE_URL = "https://www.naukri.com"
NAUKRI_SEARCH_API_URL = "https://www.naukri.com/jobapi/v3/search"
DEFAULT_LOCATION = "bangalore"
DEFAULT_CHROME_PATH = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    )
}


class NaukriSource(JobSource):
    name = "naukri"

    def __init__(self, location: str = DEFAULT_LOCATION) -> None:
        self.location = location

    def search(self, title: str, limit: int) -> list[Job]:
        session = requests.Session()
        search_url = _build_search_url(title, self.location)

        page_response = session.get(search_url, headers=HEADERS, timeout=30)
        page_response.raise_for_status()

        jobs = parse_naukri_jobs(page_response.text, limit)
        if jobs:
            return jobs

        api_response = session.get(
            NAUKRI_SEARCH_API_URL,
            params=_build_api_params(title, self.location),
            headers={
                **HEADERS,
                "Accept": "application/json",
                "appid": "109",
                "systemid": "109",
                "Referer": search_url,
            },
            timeout=30,
        )

        if api_response.status_code == 406 and "recaptcha" in api_response.text.lower():
            return self._search_with_browser(search_url, limit)

        api_response.raise_for_status()
        return parse_naukri_api_jobs(api_response.json(), limit)

    def _search_with_browser(self, search_url: str, limit: int) -> list[Job]:
        html = fetch_rendered_naukri_html(search_url)
        return parse_naukri_jobs(html, limit)


def parse_naukri_jobs(html: str, limit: int) -> list[Job]:
    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    for card in soup.find_all("div", class_="srp-jobtuple-wrapper"):
        title_elem = card.find("a", class_="title")
        if not title_elem:
            continue

        title = _text(title_elem)
        company = _text(card.find("a", class_="comp-name"))
        location = _text(card.find(class_="locWdth"))
        link = _clean(title_elem.get("href"))

        if not title or not link:
            continue

        jobs.append(
            Job(
                title=title,
                company=company,
                location=location,
                link=link,
            )
        )
        if len(jobs) >= limit:
            break

    return jobs


def parse_naukri_api_jobs(payload: dict, limit: int) -> list[Job]:
    jobs = []
    seen_links = set()

    for item in _find_job_items(payload):
        title = _first_present(item, "title", "jobTitle", "designation")
        company = _first_present(item, "companyName", "company", "company_name")
        location = _first_present(item, "location", "loc", "jobLocation")
        link = _absolute_url(_first_present(item, "jdURL", "jobUrl", "url", "link"))

        if not location:
            location = _location_from_placeholders(item.get("placeholders"))

        if not title or not link or link in seen_links:
            continue

        jobs.append(
            Job(
                title=title,
                company=company,
                location=location,
                link=link,
            )
        )
        seen_links.add(link)
        if len(jobs) >= limit:
            break

    return jobs


def fetch_rendered_naukri_html(search_url: str) -> str:
    if not DEFAULT_CHROME_PATH.exists():
        raise JobSourceError(
            "Naukri needs browser rendering, but Google Chrome was not found at "
            f"{DEFAULT_CHROME_PATH}."
        )

    try:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise JobSourceError(
            "Naukri needs browser rendering. Install Playwright with "
            "`python -m pip install playwright`."
        ) from exc

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            executable_path=str(DEFAULT_CHROME_PATH),
        )
        try:
            page = browser.new_page(user_agent=HEADERS["User-Agent"])
            page.goto(search_url, wait_until="networkidle", timeout=60000)
            try:
                page.wait_for_selector("div.srp-jobtuple-wrapper, a.title", timeout=15000)
            except PlaywrightTimeoutError:
                pass
            return page.content()
        finally:
            browser.close()


def _build_search_url(title: str, location: str) -> str:
    title_slug = _slugify(title)
    location_slug = _slugify(location)
    return f"{NAUKRI_BASE_URL}/{title_slug}-jobs-in-{location_slug}"


def _build_api_params(title: str, location: str) -> dict[str, object]:
    return {
        "noOfResults": 20,
        "urlType": "search_by_key_loc",
        "searchType": "adv",
        "keyword": title,
        "location": location,
        "pageNo": 1,
    }


def _find_job_items(value: object):
    if isinstance(value, dict):
        for key in ("jobDetails", "jobs", "list", "results"):
            items = value.get(key)
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict):
                        yield item

        if _looks_like_job(value):
            yield value

        for child in value.values():
            yield from _find_job_items(child)
    elif isinstance(value, list):
        for child in value:
            yield from _find_job_items(child)


def _looks_like_job(value: dict) -> bool:
    keys = set(value)
    title_keys = {"title", "jobTitle", "designation"}
    link_keys = {"jdURL", "jobUrl", "url", "link"}
    return bool(keys.intersection(title_keys) and keys.intersection(link_keys))


def _first_present(item: dict, *keys: str) -> str:
    for key in keys:
        value = _clean(item.get(key))
        if value:
            return value
    return ""


def _location_from_placeholders(placeholders: object) -> str:
    if not isinstance(placeholders, list):
        return ""

    for placeholder in placeholders:
        if not isinstance(placeholder, dict):
            continue
        placeholder_type = _clean(placeholder.get("type")).lower()
        if placeholder_type in {"location", "loc"}:
            return _clean(placeholder.get("label") or placeholder.get("value"))

    return ""


def _absolute_url(value: str) -> str:
    return urllib.parse.urljoin(NAUKRI_BASE_URL, value)


def _slugify(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower())
    return urllib.parse.quote(normalized.strip("-"))


def _text(element: object) -> str:
    if not element:
        return ""
    return _clean(element.get_text(" ", strip=True))


def _clean(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()
