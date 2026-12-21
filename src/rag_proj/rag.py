import requests
import numpy as np
from pathlib import Path

OLLAMA = "http://localhost:11434"
EMBED_MODEL="nomic-embed-text"
CHAT_MODEL="qwen3.5:2b"

def embed(text):
    r=requests.post(f"{OLLAMA}/api/embed", json={"model":EMBED_MODEL , "input":text})
    return np.array(r.json()["embeddings"])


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

chunks=[]
for file in Path("doc").glob("*.md"):
    chunks+= [p.strip() for p in file.read_text(encoding='utf-8').split("\n\n") if p.strip()]

print(embed(chunks))
