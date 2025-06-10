# Background Processing Feature

The backend now supports continuous processing even when WebSocket connections are lost. This ensures that recruiter agents can continue their work analyzing applicants and updating the database without interruption.

## How It Works

### Automatic Background Mode
- When a WebSocket connection is lost during agent processing, the agent automatically switches to background mode
- The agent continues processing and saves its progress to the database periodically (every 10 seconds)
- All agent outputs, tool calls, and messages are stored in the database for later retrieval

### WebSocket Reconnection
- When clients reconnect, they can retrieve the latest messages and status from the agent
- If an agent is still processing in background mode, the new WebSocket connection will attach to the existing agent
- No processing progress is lost during disconnections

## New API Endpoints

### Chat Status
```
GET /chats/{chat_id}/status
```
Returns the current status of a chat/agent:
- Whether the agent is active
- Whether it's in background mode
- WebSocket connection status
- Message count
- Trace ID

### Chat Messages
```
GET /chats/{chat_id}/messages?limit=50
```
Retrieves recent messages from a chat:
- Gets messages from active agent or database
- Supports pagination with limit parameter
- Indicates if agent is active and in background mode

### Reconnect to Chat
```
POST /chats/{chat_id}/reconnect
```
Prepares a chat for WebSocket reconnection:
- Loads agent from database if not active
- Prepares agent for new WebSocket connection
- Returns current status

### Admin Cleanup
```
POST /admin/cleanup
```
Manually triggers cleanup of inactive agents:
- Removes agents that have been inactive for more than 1 hour
- Only cleans up agents not connected to WebSockets
- Saves final state before cleanup

## Implementation Details

### Agent State Persistence
- Agent state is automatically saved to the database during processing
- Includes conversation history, messages, job information, and trace ID
- State is updated every 10 seconds during background processing

### Background Task Management
- Uses asyncio tasks for background processing
- WeakSet prevents memory leaks from background tasks
- Proper cleanup on completion or errors

### Error Handling
- Graceful degradation when WebSocket connections fail
- Continues processing in background even on errors
- State is preserved during all error conditions

## Usage Example

1. Client starts a conversation via WebSocket
2. Agent begins processing a complex analysis
3. WebSocket connection is lost (network issue, browser refresh, etc.)
4. Agent automatically continues in background mode
5. Client reconnects and retrieves latest messages
6. Processing continues seamlessly

This ensures that long-running recruiter analyses are never interrupted by connection issues. 