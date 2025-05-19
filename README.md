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
# Recruiter Agent Toolkit

This repository contains utilities for automating recruiter workflows. The
`slack` package provides a simple interface for calling the Slack API so that
OpenAI Agents can interact with Slack on behalf of recruiters.

### Slack features

The `SlackClient` exposes helper methods for common recruiting tasks:

* `send_message` - post a message to a channel
* `create_channel` - create public or private channels
* `invite_user` - invite a Slack user to a channel
* `schedule_message` - schedule a message to be sent later
* `list_channels` - list all channels in the workspace
* `get_user_info` - fetch Slack user details

## Configuration

Slack API requests require an API token. Provide this token either through the
`SLACK_API_TOKEN` environment variable or by creating a `config.yaml` file in
the repository root:

```yaml
slack_token: "xoxb-your-slack-token"
```

## Testing

Unit tests use Python's built in `unittest` framework. Run them with:

```bash
python3 -m unittest discover -s tests -v
=======
# Recruiter Agent

This repository provides basic tools to automate a recruiter's daily tasks. The
`zoom` package includes helpers for scheduling and managing Zoom meetings via
the Zoom API using only the Python standard library.

## Configuration

Copy `zoom_config.json.example` to `zoom_config.json` and fill in your Zoom JWT
token:

```bash
cp zoom_config.json.example zoom_config.json
# edit zoom_config.json and update api_key
```

## Running tests

Run the unit tests with the built-in unittest module:

```bash
python -m unittest discover -s tests
```
