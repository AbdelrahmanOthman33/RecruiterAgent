#!/bin/sh
set -e

# Start the backend
uvicorn backend.main:app --host 0.0.0.0 --port 8000 &

# Run nginx in the foreground
exec nginx -g 'daemon off;'
