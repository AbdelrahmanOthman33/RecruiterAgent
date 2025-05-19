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
