import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from job_agent.csv_store import append_jobs
from job_agent.models import Job


class CsvStoreTest(unittest.TestCase):
    def test_append_jobs_writes_header_and_skips_duplicate_links(self):
        with TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "jobs.csv"
            jobs = [
                Job("Python Developer", "Acme", "Remote", "https://example.com/1"),
                Job("Python Developer", "Acme", "Remote", "https://example.com/1"),
                Job("Data Engineer", "Beta", "Bengaluru", "https://example.com/2"),
            ]

            written_count = append_jobs(csv_path, jobs)

            self.assertEqual(written_count, 2)
            self.assertEqual(
                csv_path.read_text(encoding="utf-8").splitlines(),
                [
                    "job_title,company_name,job_location,link",
                    "Python Developer,Acme,Remote,https://example.com/1",
                    "Data Engineer,Beta,Bengaluru,https://example.com/2",
                ],
            )

    def test_append_jobs_skips_links_already_in_file(self):
        with TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "jobs.csv"
            append_jobs(
                csv_path,
                [Job("Python Developer", "Acme", "Remote", "https://example.com/1")],
            )

            written_count = append_jobs(
                csv_path,
                [
                    Job("Python Developer", "Acme", "Remote", "https://example.com/1"),
                    Job("Backend Developer", "Gamma", "Remote", "https://example.com/3"),
                ],
            )

            self.assertEqual(written_count, 1)
            self.assertIn("https://example.com/3", csv_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
