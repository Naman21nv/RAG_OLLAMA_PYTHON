---
category: faq
component: models
os: all
updated: 2026-01
---

# Ollama FAQ and Known Limitations

## Why does my RAG query sometimes pause for several seconds?

By default `OLLAMA_KEEP_ALIVE` is `5m`. After five minutes of inactivity, Ollama unloads the model from memory. The next request triggers a cold reload from disk. In a RAG script that alternates between an embedding model and a chat model, ensure both can stay loaded by checking `ollama ps` and setting `OLLAMA_KEEP_ALIVE` (for example `30m`).

## Can I send multiple chunks to `/api/embed` in one request?

Yes. Pass a JSON list of strings to the `input` field instead of calling `/api/embed` inside a Python loop. Batching significantly reduces HTTP overhead when indexing documents.

## Why is a reasoning model returning empty `content` or slow verbose text?

Models that support reasoning traces may emit thinking tokens before the final answer. Passing `"think": false` in `/api/chat` disables the reasoning trace and returns only the final answer faster, which is helpful for straightforward RAG Q&A.

## What Ollama does NOT provide out of the box

- **No built-in vector database or hybrid search:** Ollama only serves model inference and embeddings. Chunking, BM25 keyword indexing, vector storage, metadata filtering, and RRF rank fusion must be built in your application or a separate database.
- **No built-in user authentication or API keys:** The local HTTP server has no login layer or RBAC. Put a reverse proxy (such as Nginx or Caddy) in front of it if exposed outside `127.0.0.1`.
- **No built-in RAG evaluation or tracing:** You must log retrieved chunks, scores, latency, and evaluation metrics in your own pipeline.

## Difference between `stream: false` and `stream: true`

With `stream: true` (default), Ollama streams newline-delimited JSON objects as tokens arrive, reducing perceived latency in interactive UIs. With `stream: false`, the server waits until the entire reply finishes and returns one JSON object, which is simpler for scripts, batch evaluation, and JSON parsing.
