import json
from datetime import datetime
from unittest import TestCase, mock

import tools.zoom


class MeetingTests(TestCase):
    def test_create_meeting_request(self):
        client = zoom.ZoomClient(api_key="TOKEN", base_url="https://api.zoom.us/v2")
        start = datetime(2024, 1, 1, 12, 0)

        with mock.patch('urllib.request.urlopen') as mocked:
            mocked.return_value.__enter__.return_value.read.return_value = json.dumps({"id": "123"}).encode()
            result = zoom.create_meeting(client, "me", "Interview", start, 30)

        self.assertEqual(result["id"], "123")
        req = mocked.call_args[0][0]
        self.assertEqual(req.method, "POST")
        self.assertTrue(req.full_url.endswith("/users/me/meetings"))
