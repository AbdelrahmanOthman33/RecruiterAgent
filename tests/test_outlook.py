import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import unittest
from unittest.mock import patch, MagicMock
from tools.outlook import (
    send_mail,
    list_inbox,
    list_threads,
    list_thread_messages,
    reply_to_message,
    get_message_recipients,
    create_event,
    list_events,
)
from datetime import datetime
from tools.outlook.client import OutlookClient

class OutlookTests(unittest.TestCase):
    @patch('outlook.client.urllib.request.urlopen')
    def test_send_mail(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b''
        subject = 'Hello'
        body = '<p>test</p>'
        send_mail(subject, body, ['user@example.com'], client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)
        args, kwargs = mock_urlopen.call_args
        self.assertIn('/me/sendMail', args[0].full_url)

    @patch('outlook.client.urllib.request.urlopen')
    def test_list_inbox(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b'{}'
        list_inbox(client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)

    @patch('outlook.client.urllib.request.urlopen')
    def test_create_event(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b''
        start = datetime(2023, 1, 1, 10, 0)
        end = datetime(2023, 1, 1, 11, 0)
        create_event('Meet', 'Discuss', start, end, ['user@example.com'], client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)

    @patch('outlook.client.urllib.request.urlopen')
    def test_list_events(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b'{}'
        start = datetime(2023, 1, 1)
        end = datetime(2023, 1, 2)
        list_events(start, end, client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)

    @patch('outlook.client.urllib.request.urlopen')
    def test_list_threads(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b'{}'
        list_threads(client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)

    @patch('outlook.client.urllib.request.urlopen')
    def test_list_thread_messages(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b'{}'
        list_thread_messages('123', client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)

    @patch('outlook.client.urllib.request.urlopen')
    def test_reply_to_message(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b''
        reply_to_message('msgid', 'OK', to=['x@example.com'], cc=['y@example.com'], client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)
        args, _ = mock_urlopen.call_args
        self.assertIn('/reply', args[0].full_url)

    @patch('outlook.client.urllib.request.urlopen')
    def test_get_message_recipients(self, mock_urlopen):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = b'{}'
        get_message_recipients('msgid', client=OutlookClient('TOKEN'))
        self.assertTrue(mock_urlopen.called)


if __name__ == '__main__':
    unittest.main()
