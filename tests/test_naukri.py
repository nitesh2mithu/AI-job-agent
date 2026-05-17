import unittest

from job_agent.sources.naukri import (
    _build_api_params,
    _build_search_url,
    parse_naukri_api_jobs,
    parse_naukri_jobs,
)


SAMPLE_HTML = """
<div class="srp-jobtuple-wrapper">
  <a class="title" href="https://www.naukri.com/job-1">Python Developer</a>
  <a class="comp-name">Acme Tech</a>
  <div class="locWdth">Bengaluru</div>
</div>
<div class="srp-jobtuple-wrapper">
  <a class="title" href="https://www.naukri.com/job-2">Backend Developer</a>
  <a class="comp-name">Beta Labs</a>
  <div class="locWdth">Remote</div>
</div>
"""

SAMPLE_API_PAYLOAD = {
    "jobDetails": [
        {
            "title": "Software Engineer",
            "companyName": "Acme Tech",
            "jdURL": "/job-listings-software-engineer-acme-tech-noida-123",
            "placeholders": [
                {"type": "experience", "label": "2-4 Yrs"},
                {"type": "location", "label": "Noida"},
            ],
        },
        {
            "jobTitle": "Backend Engineer",
            "company": "Beta Labs",
            "jobUrl": "https://www.naukri.com/job-listings-backend-engineer-456",
            "location": "Noida",
        },
    ]
}


class NaukriTest(unittest.TestCase):
    def test_parse_naukri_jobs_uses_scratch_selectors(self):
        jobs = parse_naukri_jobs(SAMPLE_HTML, limit=10)

        self.assertEqual(len(jobs), 2)
        self.assertEqual(jobs[0].title, "Python Developer")
        self.assertEqual(jobs[0].company, "Acme Tech")
        self.assertEqual(jobs[0].location, "Bengaluru")
        self.assertEqual(jobs[0].link, "https://www.naukri.com/job-1")

    def test_parse_naukri_jobs_respects_limit(self):
        jobs = parse_naukri_jobs(SAMPLE_HTML, limit=1)

        self.assertEqual(len(jobs), 1)

    def test_build_search_url(self):
        self.assertEqual(
            _build_search_url("python developer", "bangalore"),
            "https://www.naukri.com/python-developer-jobs-in-bangalore",
        )

    def test_parse_naukri_api_jobs(self):
        jobs = parse_naukri_api_jobs(SAMPLE_API_PAYLOAD, limit=10)

        self.assertEqual(len(jobs), 2)
        self.assertEqual(jobs[0].title, "Software Engineer")
        self.assertEqual(jobs[0].company, "Acme Tech")
        self.assertEqual(jobs[0].location, "Noida")
        self.assertEqual(
            jobs[0].link,
            "https://www.naukri.com/job-listings-software-engineer-acme-tech-noida-123",
        )

    def test_build_api_params(self):
        self.assertEqual(
            _build_api_params("software engineer", "noida"),
            {
                "noOfResults": 20,
                "urlType": "search_by_key_loc",
                "searchType": "adv",
                "keyword": "software engineer",
                "location": "noida",
                "pageNo": 1,
            },
        )


if __name__ == "__main__":
    unittest.main()
