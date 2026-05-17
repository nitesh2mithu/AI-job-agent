import argparse
import urllib.error
from pathlib import Path

import requests

from job_agent.csv_store import append_jobs
from job_agent.sources.base import JobSourceError
from job_agent.sources.naukri import NaukriSource
from job_agent.sources.remote_ok import RemoteOkSource
from job_agent.sources.wellfound import WellfoundSource


SOURCES = {
    "remote-ok",
    "naukri",
    "wellfound",
}
DEFAULT_SOURCES = ["naukri", "remote-ok", "wellfound"]


def main() -> None:
    args = parse_args()
    run_search(
        title=args.title,
        location=args.location,
        output=args.output,
        limit=args.limit,
        source_names=args.sources,
    )


def run_search(
    title: str,
    location: str,
    output: Path,
    limit: int = 25,
    source_names: list[str] | None = None,
) -> int:
    source_names = source_names or DEFAULT_SOURCES
    jobs = []

    for source_name in source_names:
        source = build_source(source_name, location)
        try:
            source_jobs = source.search(title, limit)
        except NotImplementedError as exc:
            print(f"Skipping {source_name}: {exc}")
            continue
        except JobSourceError as exc:
            print(f"Skipping {source_name}: {exc}")
            continue
        except requests.RequestException as exc:
            print(f"Skipping {source_name}: network request failed: {exc}")
            continue
        except urllib.error.URLError as exc:
            print(f"Skipping {source_name}: network request failed: {exc}")
            continue

        print(f"Found {len(source_jobs)} jobs from {source_name}.")
        jobs.extend(source_jobs)

    written_count = append_jobs(output, jobs)
    print(f"Wrote {written_count} new jobs to {output}.")
    return written_count


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Find relevant jobs and save them to a local CSV file."
    )
    parser.add_argument("title", help="Job title to search for, for example 'python developer'.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("jobs.csv"),
        help="CSV file path. Defaults to jobs.csv.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=25,
        help="Maximum jobs to collect per source. Defaults to 25.",
    )
    parser.add_argument(
        "--sources",
        nargs="+",
        choices=sorted(SOURCES),
        default=DEFAULT_SOURCES,
        help="Sources to search. Defaults to all supported sources.",
    )
    parser.add_argument(
        "--location",
        default="bangalore",
        help="Location slug/value for sources that support location. Defaults to bangalore.",
    )
    return parser.parse_args()


def build_source(source_name: str, location: str):
    if source_name == "remote-ok":
        return RemoteOkSource()
    if source_name == "naukri":
        return NaukriSource(location=location)
    if source_name == "wellfound":
        return WellfoundSource()
    raise ValueError(f"Unsupported source: {source_name}")


if __name__ == "__main__":
    main()
