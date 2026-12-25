import requests
import numpy as np
from pathlib import Path

OLLAMA = "http://localhost:11434"
EMBED_MODEL="nomic-embed-text"
CHAT_MODEL="qwen3.5:2b"

# Converts text (a string or list of strings) into numeric embedding vectors via Ollama.
# Returns a 2D numpy array of shape (num_texts, embedding_dim) so we can run matrix math later.
def embed(text):
    r=requests.post(f"{OLLAMA}/api/embed", json={"model":EMBED_MODEL , "input":text})
    return np.array(r.json()["embeddings"])


# Sends a prompt to Ollama's chat model and returns the reply text.
# stream=False -> wait for the full answer in one response instead of chunks.
# think=False -> skip Qwen's reasoning trace and return only the final answer.
# r.raise_for_status() -> fail loudly on HTTP errors instead of crashing on missing JSON keys.
  # "user" -> sends the exact word "user" (Ollama requires this role name)
 # prompt -> sends whatever value was passed into ask_llm(...)
 # so quotes for user not for prompt becoz its a variable any value can come there this user ollama expect in same way
def ask_llm(prompt):
    r = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": CHAT_MODEL,
            "stream": False,
            "think": False,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["message"]["content"]


# Splits optional YAML-style frontmatter (`--- ... ---`) from the markdown body.
# Files without frontmatter (like handbook.md) return ({}, text) safely.
def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return {}, text
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return {}, text
    meta = {}
    for line in parts[1].splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip()
    return meta, parts[2]


# chunk based on the para separation, keeping each chunk's source file and metadata
# `if p.strip()` skips empty paragraphs left by extra blank lines
chunks = []
for file in Path("doc").glob("*.md"):
    meta, body = parse_frontmatter(file.read_text(encoding="utf-8"))
    for p in body.split("\n\n"):
        if p.strip():
            chunks.append(
                {
                    "id": len(chunks),
                    "text": p.strip(),
                    "source": file.name,
                    "meta": meta,
                }
            )

# 2D matrix of shape (num_chunks, embedding_dim): each row matches chunks[i]
chunk_vectors = embed([c["text"] for c in chunks])
print(f"indexed {len(chunks)} chunks ")


# Returns indices of chunks whose metadata matches every key=value pair in `filters`.
# Empty/None filters mean "no filter" -> allow all chunks.
def filter_indices(chunks, filters):
    if not filters:
        return list(range(len(chunks)))
    return [
        i
        for i, chunk in enumerate(chunks)
        if all(chunk["meta"].get(k) == v for k, v in filters.items())
    ]


# Converts user input like "os=macos, category=guide" into {"os": "macos", "category": "guide"}.
def parse_filter(raw):
    filters = {}
    for pair in raw.split(","):
        if "=" in pair:
            key, val = pair.split("=", 1)
            filters[key.strip()] = val.strip()
    return filters


# Finds the top-k chunks most similar to `question` using cosine similarity:
#   cosine_sim = (A . B) / (||A|| * ||B||)   (1 = same direction, 0 = unrelated, -1 = opposite)
# Pre-filtering runs BEFORE scoring so we only compare allowed chunks and still get up to k matches.
def retrieve(question, k=3, filters=None):
    allowed = filter_indices(chunks, filters)
    if not allowed:
        return []
    # [question] wraps the string as a 1-item list; embed(...) returns shape (1, dim),
    # so [0] unwraps that single row into a 1D vector of shape (dim,)
    q = embed([question])[0]
    # Slice only allowed rows so we skip similarity math on filtered-out chunks.
    sub_vectors = chunk_vectors[allowed]
    # Why `@` (matrix-vector multiplication)?
    #   sub_vectors is (num_allowed, dim) and q is (dim,).
    #   `@` computes the dot product of every allowed chunk row with q in one step -> shape (num_allowed,).
    #   (`*` would only multiply element-by-element without summing each row into a score.)
    # Why `axis=1` in np.linalg.norm(sub_vectors, axis=1)?
    #   axis=0 goes down rows (across chunks); axis=1 goes across columns (inside one chunk's vector).
    #   axis=1 gives each chunk's own vector length -> shape (num_allowed,).
    #   (Without axis=1 it returns one total norm; axis=0 returns norms per dimension of shape (dim,).)
    # `np.linalg.norm(q)` needs no axis because q is already 1D, giving a single scalar length.
    # Dividing by the lengths normalizes out vector size so only direction (meaning) is compared.
    scores = sub_vectors @ q / (np.linalg.norm(sub_vectors, axis=1) * np.linalg.norm(q))
    # argsort sorts lowest -> highest and returns LOCAL indices into sub_vectors (not chunks!).
    # [::-1] reverses to highest -> lowest; [:k] keeps the top k matches.
    top_local = np.argsort(scores)[::-1][:k]
    # Map each local index back to the real chunk via allowed[i].
    return [chunks[allowed[i]] for i in top_local]


while True:
    question = input("Ask: ")
    raw_filter = input("Filter (key=val, ... or blank): ").strip()
    filters = parse_filter(raw_filter) if raw_filter else None

    results = retrieve(question, filters=filters)
    if not results:
        print("\nNo chunks matched that filter.\n")
        continue

    print("\n--- Retrieved ---")
    for r in results:
        print(f"[{r['source']} | {r['meta']}] {r['text'][:80]}...")

    context = "\n\n".join(r["text"] for r in results)
    prompt = f"""Answer based on the context below only . if u dont know say i dont know 
Context:{context}

Question : {question}"""
    print("\n" + ask_llm(prompt) + "\n")
