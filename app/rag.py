import math
import re
import requests

from app.config import (
    OLLAMA_BASE_URL,
    OLLAMA_EMBED_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    SIMILARITY_THRESHOLD,
)
from app.text_splitter import split_text


OLLAMA_EMBED_URL = f"{OLLAMA_BASE_URL}/api/embed"


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def get_embedding(text):
    response = requests.post(
        OLLAMA_EMBED_URL,
        json={
            "model": OLLAMA_EMBED_MODEL,
            "input": text
        },
        timeout=180
    )

    response.raise_for_status()
    data = response.json()

    embeddings = data.get("embeddings")

    if embeddings and isinstance(embeddings, list):
        return embeddings[0]

    embedding = data.get("embedding")

    if embedding:
        return embedding

    raise ValueError("Embedding cevabı beklenen formatta değil.")


def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


def build_document_chunks(filename, text):
    chunks = split_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
    chunk_records = []

    for index, chunk in enumerate(chunks, start=1):
        clean_chunk = normalize_text(chunk)

        if not clean_chunk:
            continue

        embedding = get_embedding("search_document: " + clean_chunk)

        chunk_records.append(
            {
                "chunk_id": index,
                "filename": filename,
                "text": chunk,
                "embedding": embedding
            }
        )

    return chunk_records


def find_relevant_chunks(question, documents, top_k):
    question = normalize_text(question)

    question_embedding = get_embedding("search_query: " + question)

    scored_chunks = []

    for document in documents:
        for chunk in document["chunks"]:
            score = cosine_similarity(
                question_embedding,
                chunk["embedding"]
            )

            scored_chunks.append(
                {
                    "filename": chunk["filename"],
                    "chunk_id": chunk["chunk_id"],
                    "text": chunk["text"],
                    "score": round(score, 4)
                }
            )

    scored_chunks.sort(reverse=True, key=lambda x: x["score"])

    filtered_chunks = [
        chunk for chunk in scored_chunks
        if chunk["score"] >= SIMILARITY_THRESHOLD
    ]

    return filtered_chunks[:top_k]