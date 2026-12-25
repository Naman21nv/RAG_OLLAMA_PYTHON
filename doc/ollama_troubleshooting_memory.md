---
category: troubleshooting
component: runtime
os: all
updated: 2026-01
---

# Troubleshooting Memory, Speed, and OOM Errors

## Error: `CUDA out of memory` or Model Fails to Load

Symptoms: Server returns HTTP `500` during generation or model loading, or logs show memory allocation failures when loading a larger model or long prompt.

Likely causes and fixes:
1. **Context window (`num_ctx`) is too large.** The KV cache scales with `num_ctx` and `OLLAMA_NUM_PARALLEL`. Lower `num_ctx` to `4096` or `2048` in `options` or your Modelfile (`PARAMETER num_ctx 4096`).
2. **Model quantization exceeds available VRAM/RAM.** Switch to a smaller parameter size or a more aggressive quantization (for example, `Q4_K_M` instead of `Q8_0`, or `Q2_K` on tight hardware).
3. **Too many models loaded simultaneously.** Set `OLLAMA_MAX_LOADED_MODELS=1` or unload idle models with `keep_alive: 0` in the API request.
4. **Other apps consuming GPU memory.** Close duplicate local LLM servers, heavy browser tabs using hardware acceleration, or video editors.

## Problem: Very Slow Token Generation (CPU Fallback)

Symptoms: First token takes several seconds and generation runs at only a few tokens per second even though the machine has a GPU.

Diagnosis: Run `ollama ps` while a model is loaded and inspect the `PROCESSOR` column. If it shows `100% CPU` or a heavy CPU split (like `60% CPU / 40% GPU`), the model does not fit entirely in GPU memory.

Fixes:
- Lower `num_ctx` so the model and KV cache fit inside fast memory.
- Use a smaller model (for example `qwen3.5:2b` instead of a 14B model) or reduce concurrent requests (`OLLAMA_NUM_PARALLEL=1`).
- In RAG pipelines, avoid repeatedly swapping between an embedding model and a chat model if memory is tight; check whether `OLLAMA_MAX_LOADED_MODELS=2` fits both `nomic-embed-text` and your chat model.

## Unloading a Model Immediately

Send an empty request or set `keep_alive` to `0` so Ollama releases RAM/VRAM right away instead of waiting the default `5m`:
```bash
curl http://localhost:11434/api/chat -d '{"model": "qwen3.5:2b", "keep_alive": 0}'
```

Verification command:
```bash
ollama ps
```
