# app/rag.py

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# Load embedding model once
embed_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def embed_chunks(chunks):
    """
    Convert list of text chunks into embeddings.
    """
    embeddings = embed_model.encode(chunks)
    return np.array(embeddings)


def build_index(chunks):
    """
    Build FAISS index from text chunks.
    Returns index + embeddings.
    """

    if not chunks:
        return None, None

    embeddings = embed_chunks(chunks)
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    return index, embeddings


def retrieve(query, chunks, index, embeddings, top_k=3):
    """
    Retrieve top_k relevant chunks for a given query.

    Returns:
        retrieved_chunks (list)
        confidence (float)
    """

    # Safety checks
    if not chunks or index is None:
        return [], 0.0

    query_embedding = embed_model.encode([query])
    query_embedding = np.array(query_embedding)

    distances, indices = index.search(query_embedding, top_k)

    retrieved_chunks = []
    valid_distances = []

    for idx, dist in zip(indices[0], distances[0]):
        if 0 <= idx < len(chunks):
            retrieved_chunks.append(chunks[idx])
            valid_distances.append(dist)

    if not valid_distances:
        return [], 0.0

    # Convert L2 distance to confidence
    best_distance = min(valid_distances)
    confidence = round(1 / (1 + best_distance), 3)

    return retrieved_chunks, confidence