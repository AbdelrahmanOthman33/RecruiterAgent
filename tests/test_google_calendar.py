import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime

import tools.google_calendar


class GoogleCalendarTests(unittest.TestCase):
    def setUp(self):
        self.service = MagicMock()
        self.events = self.service.events.return_value
        # Provide fake google modules so imports succeed
        google = type('google', (), {})()
        google.oauth2 = type('oauth2', (), {})()
        google.oauth2.service_account = type('service_account', (), {})()
        google.oauth2.service_account.Credentials = MagicMock()
        googleapiclient = type('googleapiclient', (), {})()
        googleapiclient.discovery = type('discovery', (), {})()
        googleapiclient.discovery.build = MagicMock(return_value=self.service)
        self.module_patcher = patch.dict('sys.modules', {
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
        with patch('google.oauth2.service_account.Credentials.from_service_account_file', return_value=creds) as m_creds, \
             patch('googleapiclient.discovery.build', return_value=self.service) as m_build:
            creds.with_subject.return_value = creds
            service = google_calendar.build_service('cred.json')
            m_creds.assert_called_with('cred.json', scopes=google_calendar.SCOPES)
            creds.with_subject.assert_called()
            m_build.assert_called_with('calendar', 'v3', credentials=creds)
            self.assertIs(service, self.service)

    def test_create_event(self):
        start = datetime(2024, 1, 1, 12, 0)
        end = datetime(2024, 1, 1, 13, 0)
        google_calendar.create_event(self.service, 'cal', 'Meet', start, end, attendees=['a@example.com'])
        self.service.events.assert_called()
        self.events.insert.assert_called()
        self.events.insert.return_value.execute.assert_called()

    def test_list_events(self):
        start = datetime(2024, 1, 1)
        end = datetime(2024, 1, 2)
        google_calendar.list_events(self.service, 'cal', start, end)
        self.service.events.assert_called()
        self.events.list.assert_called_with(
            calendarId='cal',
            timeMin=start.isoformat(),
            timeMax=end.isoformat(),
            maxResults=100,
            singleEvents=True,
            orderBy='startTime',
        )
        self.events.list.return_value.execute.assert_called()

    def test_update_event(self):
        start = datetime(2024, 1, 1, 12, 0)
        end = datetime(2024, 1, 1, 13, 0)
        google_calendar.update_event(
            self.service,
            'cal',
            'evt',
            summary='New',
            start=start,
            end=end,
            attendees=['a@example.com'],
        )
        self.service.events.assert_called()
        self.events.patch.assert_called_with(
            calendarId='cal',
            eventId='evt',
            body={
                'summary': 'New',
                'start': {'dateTime': start.isoformat(), 'timeZone': 'UTC'},
                'end': {'dateTime': end.isoformat(), 'timeZone': 'UTC'},
                'attendees': [{'email': 'a@example.com'}],
            },
        )
        self.events.patch.return_value.execute.assert_called()

    def test_cancel_event(self):
        google_calendar.cancel_event(self.service, 'cal', 'evt')
        self.service.events.assert_called()
        self.events.delete.assert_called_with(calendarId='cal', eventId='evt')
        self.events.delete.return_value.execute.assert_called()

    def test_reschedule_event(self):
        start = datetime(2024, 1, 2, 12, 0)
        end = datetime(2024, 1, 2, 13, 0)
        google_calendar.reschedule_event(self.service, 'cal', 'evt', start, end)
        self.events.patch.assert_called_with(
            calendarId='cal',
            eventId='evt',
            body={
                'start': {'dateTime': start.isoformat(), 'timeZone': 'UTC'},
                'end': {'dateTime': end.isoformat(), 'timeZone': 'UTC'},
            },
        )
        self.events.patch.return_value.execute.assert_called()


if __name__ == '__main__':
    unittest.main()
