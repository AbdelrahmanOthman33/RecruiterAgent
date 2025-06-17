# Recruiter Agent

Utilities to help recruiters automate tasks across Gmail, Google Calendar, Outlook, Greenhouse, GitHub, Slack and Zoom. Each package provides thin wrappers around the respective APIs so they can be easily called from automation scripts or OpenAI agents.

## Installation

Clone the repository and install the dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Some integrations require credentials. Copy the example files under the
`config/` directory and fill in your secrets:

- `config/config.yaml.example` for Outlook and Slack tokens
- `config/gmail.yml.example` for Gmail service account settings
- `config/greenhouse.ini.example` for the Greenhouse API key
- `config/zoom.json.example` for a Zoom JWT token

You may also set environment variables such as `OUTLOOK_TOKEN`,
`SLACK_API_TOKEN` and `GITHUB_TOKEN` instead of using configuration files.

### Additional Environment Variables

- `SCAN_DB_CONCURRENCY` – maximum number of parallel requests when scanning the
  applicant database for potential fits. Defaults to `5`.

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

Provide an API token via the `OUTLOOK_TOKEN` environment variable or
`config/config.yaml`.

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

Wrapper functions around the Slack API (decorated with `@function_tool`):

- Send messages or schedule them for later
- Create channels and invite users
- List channels and fetch user info

Provide a token using `SLACK_API_TOKEN` or through `config/config.yaml`.

### Zoom

Minimal wrapper around the Zoom API:

- Create, update and delete meetings
- Requires a JWT token configured in `config/zoom.json`

### Salary Research

The `SalaryResearchAgent` aggregates salary information from popular sites like
Levels.fyi, Glassdoor, Payscale, Salary.com, Indeed and the Bureau of Labor
Statistics. Use it from the recruiter agent via the `salary_research_tool` to
get quick compensation insights for a given role and location.

## Running tests

The repository uses `unittest`. Run the full test suite with:

```bash
python -m unittest discover -s tests
```

