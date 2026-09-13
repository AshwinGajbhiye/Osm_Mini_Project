# Vector store for memory

import threading
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
index = faiss.IndexFlatIP(384)
_lock = threading.Lock()


def is_duplicate(lead, threshold: float = 0.85) -> bool:
    """
    Check if a lead is semantically duplicate using cosine similarity over normalized embeddings.
    Thread-safe for concurrent agent workers.
    """
    name = (lead.get("name") or "").strip()
    address = (lead.get("address") or "").strip()
    text = f"{name} | {address}".strip() if address else name
    if not text:
        return False

    vec = model.encode([text], normalize_embeddings=True).astype("float32")

    with _lock:
        if index.ntotal == 0:
            index.add(vec)
            return False

        D, _ = index.search(vec, 1)
        cosine_sim = float(D[0][0])

        if cosine_sim > threshold:
            return True

        index.add(vec)
        return False

