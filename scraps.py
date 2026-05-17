from job_agent.sources.naukri import NaukriSource


def main() -> None:
    source = NaukriSource()
    for job in source.search("python developer", limit=25):
        print(job.as_row())


if __name__ == "__main__":
    main()
