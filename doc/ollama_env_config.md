---
category: reference
component: server
os: all
updated: 2026-01
---

# Ollama Environment Variables

Ollama reads configuration environment variables when `ollama serve` starts. Changing a variable has no effect until the server process is restarted.

## Networking and Security

### `OLLAMA_HOST`
Controls the bind address and port for the HTTP server.
- Default: `127.0.0.1:11434`
- Example for LAN or Docker access: `OLLAMA_HOST=0.0.0.0:11434`
- Warning: binding to `0.0.0.0` exposes Ollama without built-in authentication. Restrict access with a firewall or reverse proxy on shared networks.

### `OLLAMA_ORIGINS`
Comma-separated list of allowed CORS origins for browser clients and extensions.
- Default: `localhost`, `0.0.0.0`, `127.0.0.1`
- Example: `OLLAMA_ORIGINS=http://localhost:5173,chrome-extension://*`

## Storage and Memory

### `OLLAMA_MODELS`
Directory path where downloaded model blobs and manifests are stored on disk. Useful when the home partition runs low on disk space.
- macOS default: `~/.ollama/models`
- Linux default: `/usr/share/ollama/.ollama/models` (or `~/.ollama/models` when run manually as a user)
- Windows default: `C:\Users\<username>\.ollama\models`

### `OLLAMA_KEEP_ALIVE`
Duration a model stays loaded in RAM or VRAM after the last request before being automatically unloaded.
- Default: `5m`
- Examples: `30s`, `30m`, `2h`, `-1` (keep loaded indefinitely), `0` (unload immediately after each request).

## Concurrency

### `OLLAMA_NUM_PARALLEL`
Maximum number of concurrent requests processed by a single loaded model instance.
- Default: `1`
- Higher values increase throughput for multi-user apps but multiply KV-cache memory usage proportionally.

### `OLLAMA_MAX_LOADED_MODELS`
Maximum number of distinct models kept loaded simultaneously (for example, holding both `nomic-embed-text` and `qwen3.5:2b` in memory at once for a RAG pipeline).
- Default: `0` (managed automatically based on available memory)
- Example: `OLLAMA_MAX_LOADED_MODELS=2`

## Diagnostics

### `OLLAMA_DEBUG`
Set `OLLAMA_DEBUG=1` to emit verbose server logs including prompt timing, GPU layer allocation, and HTTP request details.
