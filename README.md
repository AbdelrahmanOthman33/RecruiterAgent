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
