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
