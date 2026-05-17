import unittest

from job_agent.sources.remote_ok import _matches_search


class RemoteOkTest(unittest.TestCase):
    def test_matches_when_specific_search_term_is_present(self):
        self.assertTrue(_matches_search("Senior Python Engineer", {"python", "developer"}))

    def test_matches_specific_search_term_from_tags_or_description(self):
        self.assertTrue(_matches_search("Backend Developer django python", {"python", "developer"}))

    def test_does_not_match_only_generic_term_when_specific_term_is_requested(self):
        self.assertFalse(_matches_search(".NET Developer", {"python", "developer"}))

    def test_matches_generic_term_when_no_specific_term_is_requested(self):
        self.assertTrue(_matches_search(".NET Developer", {"developer"}))


if __name__ == "__main__":
    unittest.main()
