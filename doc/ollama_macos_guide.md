---
category: guide
component: server
os: macos
updated: 2026-01
---

# Ollama on macOS: Setup, Logs, and Tuning

## Viewing Server Logs on macOS

When running Ollama via the macOS desktop app (menu bar icon), server logs are written to:
```bash
~/.ollama/logs/server.log
```

Useful commands:
- Inspect recent errors: `tail -n 100 ~/.ollama/logs/server.log`
- Follow live logs during requests: `tail -f ~/.ollama/logs/server.log`

To run Ollama with debug output directly in your terminal instead, quit the Ollama menu bar app first, then run:
```bash
OLLAMA_DEBUG=1 ollama serve
```

## Setting Environment Variables on macOS

Exporting variables in `~/.zshrc` only applies to terminal sessions where you launch `ollama serve` manually. The macOS desktop app launched from Applications reads `launchctl` environment variables instead.

Set a variable for the desktop app:
```bash
launchctl setenv OLLAMA_HOST "0.0.0.0:11434"
launchctl setenv OLLAMA_KEEP_ALIVE "15m"
```

After running `launchctl setenv`, quit and reopen the Ollama app from the menu bar so the new values take effect.

Note: `launchctl setenv` settings do not persist across a full system reboot unless configured via a LaunchAgent plist.

## Model Storage Path on macOS

Downloaded models are stored in `~/.ollama/models`. To move them to an external SSD, set `OLLAMA_MODELS` via `launchctl setenv OLLAMA_MODELS "/Volumes/MySSD/ollama_models"` and restart the app.

## Apple Silicon Unified Memory Tip

On Apple Silicon Macs, CPU and GPU share unified memory. Keeping both `nomic-embed-text` and a small chat model like `qwen3.5:2b` warm in memory is fast, avoids disk reload pauses on every RAG query, and stays well within 16 GB of RAM.
