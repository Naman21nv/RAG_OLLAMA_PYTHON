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


#chunk based on the para separation
# `if p.strip()` skips empty paragraphs left by extra blank lines
chunks=[]
for file in Path("doc").glob("*.md"):
    chunks+= [p.strip() for p in file.read_text(encoding='utf-8').split("\n\n") if p.strip()]

# 2D matrix of shape (num_chunks, embedding_dim): each row is one chunk's vector
chunk_vectors= embed(chunks)
print(f"indexed {len(chunks)} chunks ")


# Finds the top-k chunks most similar to `question` using cosine similarity:
#   cosine_sim = (A . B) / (||A|| * ||B||)   (1 = same direction, 0 = unrelated, -1 = opposite)
def retrieve(question , k=3 ):
   # [question] wraps the string as a 1-item list; embed(...) returns shape (1, dim),
   # so [0] unwraps that single row into a 1D vector of shape (dim,)
   q=embed([question])[0]
   # Why `@` (matrix-vector multiplication)?
   #   chunk_vectors is (num_chunks, dim) and q is (dim,).
   #   `@` computes the dot product of every chunk row with q in one step -> shape (num_chunks,).
   #   (`*` would only multiply element-by-element without summing each row into a score.)
   # Why `axis=1` in np.linalg.norm(chunk_vectors, axis=1)?
   #   axis=0 goes down rows (across chunks); axis=1 goes across columns (inside one chunk's vector).
   #   axis=1 gives each chunk's own vector length -> shape (num_chunks,).
   #   (Without axis=1 it returns one total norm; axis=0 returns norms per dimension of shape (dim,).)
   # `np.linalg.norm(q)` needs no axis because q is already 1D, giving a single scalar length.
   # Dividing by the lengths normalizes out vector size so only direction (meaning) is compared.
   scores=chunk_vectors @ q / (np.linalg.norm(chunk_vectors ,  axis=1) * np.linalg.norm(q))
   # argsort sorts lowest -> highest and returns indices (not scores).
   # [::-1] reverses to highest -> lowest; [:k] keeps the top k matches.
   return [chunks[i] for i in np.argsort(scores)[::-1][:k]]


while True:
    question = input("Ask:")
    context="\n\n".join(retrieve(question))
    prompt=f"""Answer based on the context below only . if u dont know say i dont know 
Context:{context}

Question : {question}"""
    print("\n" + ask_llm(prompt) +"\n")
