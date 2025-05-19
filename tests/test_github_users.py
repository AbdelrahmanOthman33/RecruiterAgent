import json
import unittest
from unittest.mock import patch, MagicMock

from tools.github import users

class TestGitHubUsers(unittest.TestCase):
    @patch('urllib.request.urlopen')
    def test_get_user(self, mock_urlopen):
        username = 'octocat'
        mock_response = MagicMock()
        mock_response.__enter__.return_value = mock_response
        mock_response.read.return_value = json.dumps({'login': username}).encode()
        mock_response.status = 200
        mock_urlopen.return_value = mock_response

        data = users.get_user(username)
        self.assertEqual(data['login'], username)

    @patch('urllib.request.urlopen')
    def test_search_users(self, mock_urlopen):
        query = 'test'
        mock_response = MagicMock()
        mock_response.__enter__.return_value = mock_response
        mock_response.read.return_value = json.dumps({'items': [{'login': 'user1'}]}).encode()
        mock_response.status = 200
        mock_urlopen.return_value = mock_response

        data = users.search_users(query)
        self.assertEqual(data[0]['login'], 'user1')

    @patch('urllib.request.urlopen')
    def test_list_user_repos(self, mock_urlopen):
        username = 'octocat'
        mock_response = MagicMock()
        mock_response.__enter__.return_value = mock_response
        mock_response.read.return_value = json.dumps([{'name': 'repo1'}]).encode()
        mock_response.status = 200
        mock_urlopen.return_value = mock_response

        repos_list = users.list_user_repos(username)
        self.assertEqual(repos_list[0]['name'], 'repo1')

if __name__ == '__main__':
    unittest.main()
