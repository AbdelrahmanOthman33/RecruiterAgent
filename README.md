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
