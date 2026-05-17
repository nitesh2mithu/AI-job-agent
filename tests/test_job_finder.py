import unittest

from pathlib import Path

from job_finder import build_output_file, parse_search_input, slugify


class JobFinderTest(unittest.TestCase):
    def test_parse_search_input(self):
        self.assertEqual(
            parse_search_input("electrical engineer, noida"),
            ("electrical engineer", "noida"),
        )

    def test_parse_search_input_requires_comma(self):
        with self.assertRaises(SystemExit):
            parse_search_input("electrical engineer noida")

    def test_parse_search_input_requires_title_and_location(self):
        with self.assertRaises(SystemExit):
            parse_search_input("electrical engineer, ")

    def test_build_output_file_uses_title_and_location(self):
        self.assertEqual(
            build_output_file("Electrical Engineer", "Noida"),
            Path("jobs/electrical-engineer_noida.csv"),
        )

    def test_slugify(self):
        self.assertEqual(slugify("  Data Analyst / BI  "), "data-analyst-bi")


if __name__ == "__main__":
    unittest.main()
