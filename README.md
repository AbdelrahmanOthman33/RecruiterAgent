# RecruiterAgent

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
```
