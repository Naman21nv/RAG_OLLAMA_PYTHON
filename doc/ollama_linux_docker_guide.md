---
category: guide
component: server
os: linux
updated: 2026-01
---

# Ollama on Linux and Docker: Service Configuration

## Systemd Service Configuration (Linux)

When installed with the official Linux install script, Ollama runs as a systemd service (`ollama.service`) under the `ollama` user.

Do not edit the vendor unit file directly. Use a systemd override instead:
```bash
sudo systemctl edit ollama.service
```

Add environment variables inside the `[Service]` block:
```ini
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
Environment="OLLAMA_MODELS=/mnt/data/ollama_models"
Environment="OLLAMA_KEEP_ALIVE=10m"
```

Reload and restart:
```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

## Viewing Logs on Linux

Inspect server logs with `journalctl`:
```bash
journalctl -u ollama --no-pager -n 100
journalctl -u ollama -f
```

## Linux Storage Permissions

The default model directory for the systemd service is `/usr/share/ollama/.ollama/models`. If you relocate `OLLAMA_MODELS` to another disk or path, ensure the `ollama` system user owns or has read/write permissions on that directory (`sudo chown -R ollama:ollama /mnt/data/ollama_models`).

## Docker Deployment Notes

When running Ollama inside Docker, mount a persistent volume to `/root/.ollama` so pulled models survive container restarts, and pass configuration via environment variables:
```yaml
services:
  ollama:
    image: ollama/ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_KEEP_ALIVE=10m
```

If a separate Python app container calls Ollama on the host (rather than inside the same Compose network), use `http://host.docker.internal:11434` instead of `localhost:11434`.
