# Krafzen Local AI Node — Architecture

## Overview
This system allows Krafzen Cloud to offload heavy AI workloads (chat, OCR, document processing) to a local machine running its own AI runtime, while staying connected and synced with the cloud.

## Architecture

```
Krafzen Cloud
     ↓
Hybrid Router
     ↓
Local AI Node (this repo)
```

## Cloud Responsibilities
- User authentication (Supabase JWT)
- Job queuing and routing decisions
- Storing and serving results to the frontend
- Cloud-side endpoints for node registration, auth, and heartbeats (in progress — not yet built as of Week 1)

## Local Node Responsibilities
- Running AI models locally via Ollama (Llama3, Qwen, embedding models)
- Exposing a local API (FastAPI, port 8000) for health checks, chat, processing, and OCR
- Registering itself with Krafzen Cloud on startup
- Sending periodic heartbeats to confirm it's online and ready for jobs
- Polling the cloud for queued jobs (consistent with existing worker pattern used elsewhere in the system)

## Sync Architecture
- On startup, the local node attempts to register with the cloud (`POST /agent/register`), receiving a `device_id` and `device_token`
- These credentials are persisted to a local file (`device_token.json`) so they survive restarts
- Every 30 seconds, the node sends a heartbeat (`POST /agent/heartbeat`) reporting status and active job count
- The node polls the cloud for queued jobs every 5 seconds (rather than the cloud pushing jobs), matching the existing pattern used by other workers in the system

## Security Model
- User-level requests use Supabase JWT (Bearer token)
- Local node registration/heartbeat will use a separate per-device token issued at registration time, since a headless node can't hold a user session
- All communication intended to run over HTTPS in production

## Deployment
- Local node runs as a Python FastAPI service on `localhost:8000`
- Ollama runs alongside it as the local AI runtime
- Both are intended to start automatically on machine boot for production use

## Current Status / Known Gaps
- Cloud-side endpoints (`/auth/login`, `/agent/register`, `/agent/heartbeat`) are placeholders — not yet built on the cloud side. Ownership of this work is still being clarified.
- Local node code degrades gracefully when these endpoints are unreachable (logs the failure, does not crash), so local development can continue independently.
