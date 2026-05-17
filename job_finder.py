import re
from pathlib import Path

from job_agent.main import DEFAULT_SOURCES, run_search


OUTPUT_DIR = Path("jobs")
RESULT_LIMIT_PER_SOURCE = 25


def main() -> None:
    print("AI Job Agent")
    print('Enter search in this format: "job title, location"')

    user_input = input("Search: ").strip()
    title, location = parse_search_input(user_input)
    output_file = build_output_file(title, location)

    print(f"Searching for {title!r} jobs in {location!r}...")
    print(f"Saving results to {output_file}...")
    run_search(
        title=title,
        location=location,
        output=output_file,
        limit=RESULT_LIMIT_PER_SOURCE,
        source_names=DEFAULT_SOURCES,
    )


def parse_search_input(user_input: str) -> tuple[str, str]:
    if "," not in user_input:
        raise SystemExit('Invalid input. Please use this format: "job title, location"')

    title, location = (part.strip() for part in user_input.split(",", 1))
    if not title or not location:
        raise SystemExit('Invalid input. Please use this format: "job title, location"')

    return title, location


def build_output_file(title: str, location: str) -> Path:
    title_slug = slugify(title)
    location_slug = slugify(location)
    return OUTPUT_DIR / f"{title_slug}_{location_slug}.csv"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "search"


if __name__ == "__main__":
    main()
