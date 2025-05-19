# Recruiter Agent

Utilities to help recruiters automate tasks across Gmail, Google Calendar, Outlook, Greenhouse, GitHub, Slack and Zoom. Each package provides thin wrappers around the respective APIs so they can be easily called from automation scripts or OpenAI agents.

## Installation

Clone the repository and install the dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Some integrations require credentials. Example configuration files are included:

- `config.yml` and `config.yaml` for Gmail, Outlook and Slack settings
- `config_example.ini` for the Greenhouse Harvest API key
- `zoom_config.json.example` for a Zoom JWT token

Set environment variables such as `OUTLOOK_TOKEN`, `SLACK_API_TOKEN` and `GITHUB_TOKEN` if you do not want to use the config files.

## Packages

### Gmail

Utilities for interacting with Gmail via the Google API:

- Build a service using a service account
- Send emails or create drafts with optional CC/BCC
- List messages and threads
- Reply to an existing thread

### Google Calendar

Helpers for scheduling and managing events:

- Create, list and update events
- Cancel or reschedule existing events

### Outlook

Wrapper functions around the Microsoft Graph API:

- Send mail and reply to messages
- List inbox threads and thread messages
- Create and list calendar events

Provide an API token via the `OUTLOOK_TOKEN` environment variable or `config.yaml`.

### Greenhouse

Tools for the Greenhouse Harvest API:

- List jobs and retrieve a single job
- List or create candidates
- Schedule interviews and create job posts
- List prospects and applications

### GitHub

Simple helpers for the GitHub REST API:

- Get repository details or list issues
- List repository contents
- Retrieve user information, search users and list user repositories

Authentication is optional but recommended. Set `GITHUB_TOKEN` for higher rate limits.

### Slack

Slack API client used by automation scripts:

- Send messages or schedule them for later
- Create channels and invite users
- List channels and fetch user info

Provide a token using `SLACK_API_TOKEN` or through `config.yaml`.

### Zoom

Minimal wrapper around the Zoom API:

- Create, update and delete meetings
- Requires a JWT token configured in `zoom_config.json`

## Running tests

The repository uses `unittest`. Run the full test suite with:

```bash
python -m unittest discover -s tests
```

