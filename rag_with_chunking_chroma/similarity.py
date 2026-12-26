import numpy as np
from embeddings import create_embedding, create_text_embedding
from openai import OpenAI

import string

def cosine_similarity(vector1, vector2):
    v1 = np.array(vector1)
    v2 = np.array(vector2)

    return np.dot(v1, v2) / (
        np.linalg.norm(v1) * np.linalg.norm(v2)
    )

def semantic_search(
        client: OpenAI,
        embedding_model: str,
        query: str,
        chunk_embedding,
        top_k: int = 5      
):
    query_embedding = create_text_embedding(query, client, embedding_model)
    results = []
    for key, value in chunk_embedding:
        score = cosine_similarity(value, query_embedding)
        # if score >= 0.40:
        results.append({
                "chunk_id": key,
                "score": score
        })
    results = sorted(results, key=lambda item: item["score"], reverse=True)
    return results[:top_k]

def hybrid_semantic_keyword_search(
    client: OpenAI,
    embedding_model: str,
    query: str,
    chunk_text,
    chunk_embedding,
    semantic_weight: float = 0.7,
    keyword_weight: float = 0.3
):
    query = query.translate(str.maketrans("", "", string.punctuation))
    query_words = set(query.lower().split())
    query_embeddings = create_text_embedding(query, client, embedding_model)
    results = []
    for key, value in chunk_text.items():
        chunk_text = value["chunk_text"].translate(str.maketrans("", "", string.punctuation))
        print(chunk_text[:100])
        keyword_match = keyword_score(query_words, chunk_text)
        semantic_score = cosine_similarity(query_embeddings, chunk_embedding[key])
        combined_score = (keyword_weight*keyword_match+semantic_score*semantic_weight)
        if combined_score > 0.35:
            results.append(
                {
                    "c_id": key,
                    "text": value["chunk_text"], 
                    "c_score": combined_score, 
                    "k_score": keyword_match,
                    "s_score": semantic_score
                }
        )
    results = sorted(results, key = lambda item: item["c_score"], reverse=True)
    return results[:20]

def keyword_score(
    query_words: set,
    text: str
):
    text_words = set(
        text.lower().split()
    ) 
    if not query_words:
        return 0.0
    matches = (query_words&text_words)
    return len(matches)/len(query_words)

def keyword_score_chroma(
    query: set,
    text: str
):
    text = text.translate(str.maketrans("", "", string.punctuation))
    query = query.translate(str.maketrans("", "", string.punctuation))
    
    text_words = set(
        text.lower().split()
    )
    query_words = set(
        query.lower().split()
    ) 

    if not query_words:
        return 0.0
    matches = (query_words&text_words)
    return len(matches)/len(query_words)

def calculate_combined_score(
    k_score: int,
    s_score: int,
    k_weight: float = 0.3,
    s_weight: float = 0.7
):
    return (k_score*k_weight + s_score*s_weight)