import unittest

from job_agent.sources.wellfound import _build_search_url, parse_wellfound_jobs


JSON_LD_HTML = """
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "JobPosting",
  "title": "Python Developer",
  "hiringOrganization": {"name": "Acme AI"},
  "jobLocation": {
    "@type": "Place",
    "address": {
      "addressLocality": "Bengaluru",
      "addressCountry": "India"
    }
  },
  "url": "https://wellfound.com/jobs/123-python-developer"
}
</script>
"""


HTML_CARD = """
<div class="job-card">
  <a href="/jobs/456-backend-engineer">Backend Engineer</a>
  <a href="/company/beta-labs">Beta Labs</a>
  <span class="location">Remote</span>
</div>
"""


class WellfoundTest(unittest.TestCase):
    def test_parse_wellfound_json_ld_jobs(self):
        jobs = parse_wellfound_jobs(JSON_LD_HTML, limit=10)

        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].title, "Python Developer")
        self.assertEqual(jobs[0].company, "Acme AI")
        self.assertEqual(jobs[0].location, "Bengaluru, India")
        self.assertEqual(jobs[0].link, "https://wellfound.com/jobs/123-python-developer")

    def test_parse_wellfound_html_cards(self):
        jobs = parse_wellfound_jobs(HTML_CARD, limit=10)

        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].title, "Backend Engineer")
        self.assertEqual(jobs[0].company, "Beta Labs")
        self.assertEqual(jobs[0].location, "Remote")
        self.assertEqual(jobs[0].link, "https://wellfound.com/jobs/456-backend-engineer")

    def test_build_search_url(self):
        self.assertEqual(
            _build_search_url("python developer"),
            "https://wellfound.com/jobs?q=python+developer",
        )


if __name__ == "__main__":
    unittest.main()
