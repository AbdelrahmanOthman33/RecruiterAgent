import os
import sys
import unittest
from unittest.mock import patch, MagicMock
import types

# Ensure the tools package is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Provide a minimal requests module so linkedin imports succeed
import tests.requests as requests_stub
requests_stub.__path__ = []
exceptions_mod = types.SimpleNamespace(
    HTTPError=Exception, ConnectionError=Exception, Timeout=Exception
)
requests_stub.exceptions = exceptions_mod
sys.modules["requests"] = requests_stub
sys.modules["requests.exceptions"] = exceptions_mod

from tools.linkedin import linkedin


class LinkedInTests(unittest.TestCase):
    def test_make_request_get(self):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"data": 1}
        mock_resp.raise_for_status.return_value = None
        with patch("tools.linkedin.linkedin.requests.get", return_value=mock_resp) as m_get, \
             patch("time.sleep"):
            data = linkedin.make_request("http://test", {}, method="GET")
        m_get.assert_called_with("http://test", headers={}, params=None, timeout=30)
        self.assertEqual(data, {"data": 1})

    def test_make_request_post_204(self):
        mock_resp = MagicMock()
        mock_resp.status_code = 204
        mock_resp.json.return_value = {}
        mock_resp.raise_for_status.return_value = None
        with patch("tools.linkedin.linkedin.requests.post", return_value=mock_resp) as m_post, \
             patch("time.sleep"):
            data = linkedin.make_request("http://test", {}, method="POST")
        m_post.assert_called_with("http://test", headers={}, params=None, json=None, timeout=30)
        self.assertEqual(data, {})

    def test_get_auth_headers(self):
        with patch("tools.linkedin.linkedin.ACCESS_TOKEN", "token"):
            headers = linkedin.get_auth_headers()
        self.assertEqual(headers["Authorization"], "Bearer token")
        self.assertEqual(headers["Content-Type"], "application/json")

    def test_get_profile_picture(self):
        sample_profile = {
            "profilePicture": {
                "displayImage": {
                    "elements": [
                        {
                            "width": 1,
                            "height": 1,
                            "identifiers": [
                                {"identifier": "http://pic"}
                            ],
                        }
                    ]
                }
            }
        }
        with patch("tools.linkedin.linkedin.get_user_profile", return_value=sample_profile):
            pic = linkedin.get_profile_picture("uid")
        self.assertEqual(pic, "http://pic")

    def test_check_connection(self):
        connections = {
            "elements": [
                {"miniProfile": {"id": "abc"}},
                {"miniProfile": {"id": "uid"}},
            ]
        }
        with patch("tools.linkedin.linkedin.get_my_connections", return_value=connections):
            self.assertTrue(linkedin.check_connection("uid"))
            self.assertFalse(linkedin.check_connection("xyz"))

    def test_format_job_for_display(self):
        job = {
            "title": {"text": "Engineer"},
            "companyDetails": {"company": {"name": "ACME"}},
            "formattedLocation": "Remote",
            "description": {"text": "Do stuff"},
        }
        out = linkedin.format_job_for_display(job)
        self.assertIn("Engineer", out)
        self.assertIn("ACME", out)
        self.assertIn("Remote", out)

    def test_extract_profile_fields(self):
        profile = {
            "skills": {"elements": [{"skill": {"name": "Python"}}]},
            "positions": {
                "elements": [{"title": "Dev", "companyName": "ACME", "description": "work"}]
            },
            "educations": {
                "elements": [{"schoolName": "Uni", "degreeName": "BS"}]
            },
        }
        skills = linkedin.extract_skills_from_profile(profile)
        positions = linkedin.extract_positions_from_profile(profile)
        education = linkedin.extract_education_from_profile(profile)
        self.assertEqual(skills, ["Python"])
        self.assertEqual(positions[0]["title"], "Dev")
        self.assertEqual(education[0]["school"], "Uni")


if __name__ == "__main__":
    unittest.main()