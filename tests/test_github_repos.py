import json
import unittest
from unittest.mock import patch, MagicMock

from tools.github import repos

class TestGitHubRepos(unittest.TestCase):
    @patch('urllib.request.urlopen')
    def test_get_repo(self, mock_urlopen):
        owner = 'octocat'
        repo_name = 'hello-world'
        mock_response = MagicMock()
        mock_response.__enter__.return_value = mock_response
        mock_response.read.return_value = json.dumps({'name': repo_name}).encode()
        mock_response.status = 200
        mock_urlopen.return_value = mock_response

        data = repos.get_repo(owner, repo_name)
        self.assertEqual(data['name'], repo_name)

    @patch('urllib.request.urlopen')
    def test_list_repo_issues(self, mock_urlopen):
        owner = 'octocat'
        repo_name = 'hello-world'
        mock_response = MagicMock()
        mock_response.__enter__.return_value = mock_response
        mock_response.read.return_value = json.dumps([{'title': 'issue1'}]).encode()
        mock_response.status = 200
        mock_urlopen.return_value = mock_response

        issues = repos.list_repo_issues(owner, repo_name)
        self.assertEqual(issues[0]['title'], 'issue1')

    @patch('urllib.request.urlopen')
    def test_list_repo_contents(self, mock_urlopen):
        owner = 'octocat'
        repo_name = 'hello-world'
        mock_response = MagicMock()
        mock_response.__enter__.return_value = mock_response
        mock_response.read.return_value = json.dumps([{'name': 'README.md'}]).encode()
        mock_response.status = 200
        mock_urlopen.return_value = mock_response

        contents = repos.list_repo_contents(owner, repo_name)
        self.assertEqual(contents[0]['name'], 'README.md')

if __name__ == '__main__':
    unittest.main()
