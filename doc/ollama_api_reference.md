---
category: reference
component: api
os: all
updated: 2026-01
---

# Ollama REST API Reference

Ollama exposes a local HTTP API on `http://localhost:11434` by default. All endpoints accept and return JSON.

## Chat Endpoint (`POST /api/chat`)

Generates the next assistant message in a conversation using a list of role-tagged messages (`system`, `user`, `assistant`, `tool`).

Key request fields:
- `model` (string, required): model name such as `qwen3.5:2b`.
- `messages` (array, required): conversation history objects with `role` and `content`.
- `stream` (bool, default `true`): set to `false` to return a single JSON response instead of newline-delimited JSON chunks.
- `think` (bool, optional): for reasoning-capable models, set to `false` to omit the thinking trace from the response.
- `format` (string or JSON schema, optional): set to `"json"` or pass a JSON Schema object to constrain output to structured JSON.
- `keep_alive` (string or number, optional): overrides `OLLAMA_KEEP_ALIVE` for this request (for example `"10m"`, `0`, or `-1`).
- `options` (object, optional): runtime generation parameters.

Common `options` fields:
- `temperature` (float, default `0.8`): lower values (`0.0` to `0.2`) produce more deterministic, factual answers; higher values increase variety.
- `top_p` (float, default `0.9`): nucleus sampling threshold; lower values narrow token choices.
- `top_k` (int, default `40`): limits each step to the top K candidate tokens.
- `num_predict` (int): maximum number of tokens to generate.
- `num_ctx` (int): context window size in tokens allocated for the prompt and response.

## Embeddings Endpoint (`POST /api/embed`)

Converts one string or a batch of strings into dense float vectors for semantic search and RAG.

Key request fields:
- `model` (string, required): embedding model such as `nomic-embed-text`.
- `input` (string or array of strings, required): text(s) to embed.

Response returns `embeddings` as a 2D array where each inner list matches the corresponding input item in order.

## Inspecting Models (`GET /api/tags` and `GET /api/ps`)

- `GET /api/tags` lists models downloaded on disk along with size and digest metadata.
- `GET /api/ps` lists models currently loaded in RAM or VRAM, showing memory usage and expiration time (`expires_at`).

## Common HTTP Error Codes

- `400 Bad Request`: malformed JSON body or unsupported parameter type.
- `404 Not Found`: requested model name is not pulled locally (run `ollama pull <model>`).
- `500 Internal Server Error`: runtime crash, out-of-memory failure, or backend load error; inspect the server logs for details.
