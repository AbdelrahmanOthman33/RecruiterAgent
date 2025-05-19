import os
import unittest
from unittest import mock

from tools.slack import SlackClient


class SlackClientTestCase(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, {"SLACK_API_TOKEN": "test-token"})
        self.addCleanup(patcher.stop)
        patcher.start()
        self.client = SlackClient()

    def _mock_urlopen(self):
        return mock.patch("urllib.request.urlopen")

    def test_send_message(self):
        with self._mock_urlopen() as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = b"{}"
            self.client.send_message("C123", "hello")
            req = urlopen.call_args.args[0]
            self.assertTrue(req.full_url.endswith("/chat.postMessage"))
            body = req.data.decode()
            self.assertIn("channel=C123", body)
            self.assertIn("text=hello", body)

    def test_create_channel(self):
        with self._mock_urlopen() as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = b"{}"
            self.client.create_channel("general", False)
            req = urlopen.call_args.args[0]
            self.assertTrue(req.full_url.endswith("/conversations.create"))
            body = req.data.decode()
            self.assertIn("name=general", body)
            self.assertIn("is_private=False", body)

    def test_invite_user(self):
        with self._mock_urlopen() as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = b"{}"
            self.client.invite_user("C123", "U222")
            req = urlopen.call_args.args[0]
            self.assertTrue(req.full_url.endswith("/conversations.invite"))
            body = req.data.decode()
            self.assertIn("channel=C123", body)
            self.assertIn("users=U222", body)

    def test_schedule_message(self):
        with self._mock_urlopen() as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = b"{}"
            self.client.schedule_message("C1", "hi", 12345)
            req = urlopen.call_args.args[0]
            self.assertTrue(req.full_url.endswith("/chat.scheduleMessage"))
            body = req.data.decode()
            self.assertIn("channel=C1", body)
            self.assertIn("text=hi", body)
            self.assertIn("post_at=12345", body)

    def test_list_channels(self):
        with self._mock_urlopen() as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = b"{}"
            self.client.list_channels()
            req = urlopen.call_args.args[0]
            self.assertTrue(req.full_url.endswith("/conversations.list?"))

    def test_get_user_info(self):
        with self._mock_urlopen() as urlopen:
            urlopen.return_value.__enter__.return_value.read.return_value = b"{}"
            self.client.get_user_info("U123")
            req = urlopen.call_args.args[0]
            self.assertTrue(req.full_url.endswith("/users.info?user=U123"))


if __name__ == "__main__":
    unittest.main()
