# RecruiterAgent Gmail Tools

This repository contains utilities for recruiters to manage Gmail through the Google API. The
`Gmail` package exposes helper functions that can be used in conjunction with OpenAI agents. It
supports sending messages with CC/BCC recipients and replying to existing threads.

### Features

- Build a Gmail service from a service account
- Send emails and create drafts with optional CC/BCC recipients
- List and retrieve messages or threads
- Reply to a thread by specifying the thread ID

## Setup

1. Create a Google Cloud project and enable the Gmail API.
2. Generate a **service account** and download the JSON credentials file.
3. Update `config.yml` with the path to your credentials file.
4. Install dependencies:

```bash
pip install google-api-python-client google-auth
```

## Running Tests

The project uses `unittest`. To run the test suite:

```bash
python -m unittest discover -s tests
```

The tests rely on mocks and do not perform real API calls.
# Google Calendar

Utilities for scheduling and listing events using the Google Calendar API.
- `google_calendar.create_event(service, calendar_id, summary, start, end, attendees=None)`
- `google_calendar.list_events(service, calendar_id, time_min, time_max)`
- `google_calendar.update_event(service, calendar_id, event_id, summary=None, start=None, end=None, attendees=None)`
- `google_calendar.cancel_event(service, calendar_id, event_id)`
- `google_calendar.reschedule_event(service, calendar_id, event_id, start, end)`

# RecruiterAgent

This repository provides tooling for recruiters. The `/outlook` package contains
helpers that automate common Outlook tasks such as sending emails and scheduling
meetings.

The module also provides utilities for reading conversation threads and replying
to messages including CC/BCC handling.

## Configuration

Set the `OUTLOOK_TOKEN` environment variable with a valid Microsoft Graph API
token or edit `config.yaml` with your token.

```
export OUTLOOK_TOKEN="<ACCESS_TOKEN>"
```

## Tests

Run the tests with `python -m unittest` from the repository root.
This repository provides utilities to automate recruiter tasks using the Greenhouse Harvest API.  
It includes helper functions for common operations such as listing jobs and candidates, creating
candidates, scheduling interviews, posting job posts, and retrieving prospects or previous
applications.

## Configuration

1. Copy `config_example.ini` to `config.ini` and fill in your Greenhouse API key under the `[greenhouse]` section.
2. Alternatively, set the environment variable `GREENHOUSE_API_KEY`.
3. Optionally set `GREENHOUSE_API_BASE_URL` to override the API base URL.

## Installation

```bash
pip install -r requirements.txt
```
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

Run the test suite with `pytest`:

```bash
pytest
```

## Usage

Import the desired helpers from the `greenhouse` package:

```python
from greenhouse import (
    get_jobs,
    get_job,
    list_candidates,
    create_candidate,
    schedule_interview,
    create_job_post,
    list_prospects,
    list_applications,
)
Unit tests use Python's built in `unittest` framework. Run them with:

```bash
python3 -m unittest discover -s tests -v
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
