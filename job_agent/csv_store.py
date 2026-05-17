import csv
from pathlib import Path

from .models import Job


FIELDNAMES = ["job_title", "company_name", "job_location", "link"]


def load_existing_links(csv_path: Path) -> set[str]:
    if not csv_path.exists():
        return set()

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        return {
            row.get("link", "").strip()
            for row in reader
            if row.get("link", "").strip()
        }


def append_jobs(csv_path: Path, jobs: list[Job]) -> int:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    existing_links = load_existing_links(csv_path)

    new_jobs = []
    seen_links = set(existing_links)
    for job in jobs:
        link = job.link.strip()
        if not link or link in seen_links:
            continue
        new_jobs.append(job)
        seen_links.add(link)

    if not new_jobs:
        return 0

    file_exists = csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        if not file_exists or csv_path.stat().st_size == 0:
            writer.writeheader()
        writer.writerows(job.as_row() for job in new_jobs)

    return len(new_jobs)

