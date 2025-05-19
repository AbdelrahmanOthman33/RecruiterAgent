import unittest
from unittest.mock import MagicMock, patch

import types
import sys

import tools.Gmail


class TestGmailModule(unittest.TestCase):
    def setUp(self):
        self.service = MagicMock()
        self.users = self.service.users.return_value
        self.messages = self.users.messages.return_value
        self.drafts = self.users.drafts.return_value
        self.threads = self.users.threads.return_value
        # Provide fake google modules so imports in Gmail.build_service succeed
        google = types.ModuleType('google')
        google.oauth2 = types.ModuleType('oauth2')
        google.oauth2.service_account = types.ModuleType('service_account')
        google.oauth2.service_account.Credentials = MagicMock()
        googleapiclient = types.ModuleType('googleapiclient')
        googleapiclient.discovery = types.ModuleType('discovery')
        googleapiclient.discovery.build = MagicMock(return_value=self.service)
        self.module_patcher = patch.dict(sys.modules, {
            'google': google,
            'google.oauth2': google.oauth2,
            'google.oauth2.service_account': google.oauth2.service_account,
            'googleapiclient': googleapiclient,
            'googleapiclient.discovery': googleapiclient.discovery,
        })
        self.module_patcher.start()

    def tearDown(self):
        self.module_patcher.stop()

    def test_build_service(self):
        creds = MagicMock()
        creds.with_subject.return_value = creds
        with patch('google.oauth2.service_account.Credentials.from_service_account_file', return_value=creds) as m_creds, \
             patch('googleapiclient.discovery.build', return_value=self.service) as m_build:
            service = Gmail.build_service('cred.json')
            m_creds.assert_called_with('cred.json', scopes=Gmail.SCOPES)
            creds.with_subject.assert_called()
            m_build.assert_called_with('gmail', 'v1', credentials=creds)
            self.assertIs(service, self.service)

    def test_send_email(self):
        with patch('Gmail._create_message', return_value={'raw': 'data'}) as m_create:
            Gmail.send_email(
                self.service,
                'me',
                'to@example.com',
                'Subject',
                'Body',
                cc=['c1@example.com'],
                bcc=['b1@example.com'],
            )
            m_create.assert_called_with(
                'me', 'to@example.com', 'Subject', 'Body', cc=['c1@example.com'], bcc=['b1@example.com']
            )
        self.messages.send.assert_called()
        self.messages.send.return_value.execute.assert_called()

    def test_list_messages(self):
        Gmail.list_messages(self.service, user_id='me')
        self.messages.list.assert_called_with(userId='me', q=None, labelIds=None, maxResults=100)
        self.messages.list.return_value.execute.assert_called()

    def test_get_message(self):
        Gmail.get_message(self.service, user_id='me', msg_id='123')
        self.messages.get.assert_called_with(userId='me', id='123', format='full')
        self.messages.get.return_value.execute.assert_called()

    def test_create_draft(self):
        with patch('Gmail._create_message', return_value={'raw': 'data'}) as m_create:
            Gmail.create_draft(
                self.service,
                'me',
                'to@example.com',
                'Subject',
                'Body',
                cc=['c1@example.com'],
                bcc=['b1@example.com'],
            )
            m_create.assert_called_with(
                'me', 'to@example.com', 'Subject', 'Body', cc=['c1@example.com'], bcc=['b1@example.com']
            )
        self.drafts.create.assert_called()
        self.drafts.create.return_value.execute.assert_called()

    def test_list_threads(self):
        Gmail.list_threads(self.service, user_id='me')
        self.threads.list.assert_called_with(userId='me', q=None, labelIds=None, maxResults=100)
        self.threads.list.return_value.execute.assert_called()

    def test_get_thread(self):
        Gmail.get_thread(self.service, user_id='me', thread_id='123')
        self.threads.get.assert_called_with(userId='me', id='123', format='full')
        self.threads.get.return_value.execute.assert_called()

    def test_reply_to_thread(self):
        with patch('Gmail._create_message', return_value={'raw': 'data'}) as m_create:
            Gmail.reply_to_thread(
                self.service,
                sender='me',
                to='to@example.com',
                subject='Subject',
                body='Body',
                thread_id='tid',
                cc=['c1@example.com'],
                bcc=['b1@example.com'],
            )
            m_create.assert_called_with(
                'me', 'to@example.com', 'Subject', 'Body', cc=['c1@example.com'], bcc=['b1@example.com']
            )
        self.messages.send.assert_called_with(userId='me', body={'raw': 'data'}, threadId='tid')
        self.messages.send.return_value.execute.assert_called()


if __name__ == '__main__':
    unittest.main()

