# Recruiter Agent

This repository provides tools for automating common recruiting tasks. The
modules under `github/` expose functions for interacting with the GitHub REST
API. They can be used as function calls by OpenAI agents or other automation
scripts.

### GitHub utilities
The following helpers are available:

- `github.repos.get_repo(owner, repo)` - fetch repository details
- `github.repos.list_repo_issues(owner, repo, state='open')` - list issues
- `github.repos.list_repo_contents(owner, repo, path='')` - list files at a repository path
- `github.users.get_user(username)` - fetch user info
- `github.users.search_users(query, per_page=30)` - search users
- `github.users.list_user_repos(username, per_page=30)` - list repositories for a user

## Configuration
Some GitHub endpoints require authentication. Set a GitHub personal access token
in the `GITHUB_TOKEN` environment variable. The helper `github/config.py`
reads this environment variable when making requests.


Example `.env` file:

```
GITHUB_TOKEN=your_token_here
```

Run the test suite with:

```
python -m unittest discover tests
```

