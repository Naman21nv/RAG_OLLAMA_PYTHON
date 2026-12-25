---
category: troubleshooting
component: server
os: all
updated: 2026-01
---

# Troubleshooting Connection and Network Errors

## Error: `ECONNREFUSED` or `Connection refused` on port `11434`

Symptoms: Python `requests.exceptions.ConnectionError`, `curl: (7) Failed to connect to localhost port 11434`, or client timeouts when calling `/api/chat` or `/api/embed`.

Likely causes and fixes:
1. **Server is not running.** Start the desktop app or run `ollama serve` in a terminal.
2. **Server bound to a different host or port.** Verify `OLLAMA_HOST` matches the URL your client calls.
3. **Client runs inside Docker.** Inside a container, `localhost` refers to the container itself, not the host machine. Connect to `http://host.docker.internal:11434` from the container, and ensure the host server binds with `OLLAMA_HOST=0.0.0.0:11434`.
4. **Proxy environment variables hijacking localhost.** Corporate VPNs or shell variables (`http_proxy`, `https_proxy`) can route loopback traffic away from `127.0.0.1`. Add `127.0.0.1,localhost` to `no_proxy` / `NO_PROXY`.

Verification command:
```bash
curl http://localhost:11434/api/tags
```

## Error: `bind: address already in use` on `127.0.0.1:11434`

Symptoms: Running `ollama serve` fails immediately complaining that port `11434` is already bound.

Cause: Another Ollama instance (such as the menu bar app on macOS or the systemd service on Linux) is already running in the background.

Fix:
- Quit the background app/service before launching `ollama serve` manually, or run the second instance on a different port with `OLLAMA_HOST=127.0.0.1:11435 ollama serve`.

Verification command:
```bash
lsof -i :11434
```

## Error: `403 Forbidden` from Browser Clients (CORS)

Symptoms: `curl` and Python `requests` work normally, but a browser frontend running on another port or domain receives HTTP `403`.

Cause: Ollama blocks cross-origin browser requests whose `Origin` header is not allowed by `OLLAMA_ORIGINS`.

Fix: Add the frontend origin to `OLLAMA_ORIGINS` (for example `OLLAMA_ORIGINS=http://localhost:5173`) and restart Ollama.
