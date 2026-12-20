import fitz  # PyMuPDF
from typing import List, Dict
from document_splitter import chunk_document
from openai import OpenAI
from dotenv import load_dotenv
import numpy as np
#allows  to load environment variables from a .env file

import os

load_dotenv()

def connect_client():
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    print(api_key, base_url)
    client = OpenAI(
        base_url=base_url,
        api_key=api_key
    )
    return client

def get_embedding(
        client: OpenAI,
        query: str
):
    response = client.embeddings.create(
        model = os.getenv("EMBED_MODEL"),
        input = query
    ) 
    return response.data[0].embedding

def prepare_chunks_to_vector_mapping(
        client: OpenAI,
        chunked_document: List[Dict]
):
    chunked_document_embed = {}
    chunked_document_text = {}
    print('Started chunking, and create embeddings for them!')
    for chunk in chunked_document:     
        embedding = get_embedding(client, chunk['text'])
        chunked_document_embed[chunk['chunk_id']] = embedding
        chunked_document_text[chunk['chunk_id']] = chunk['text']
    return {'embed_map': chunked_document_embed, 'text_map': chunked_document_text}

def pdf_to_chunks(
    pdf_path: str,
    target_words: int = 500,
    overlap_words: int = 90
) -> List[Dict]:
    doc = fitz.open(pdf_path)
    full_text_pages = []

    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            # Optional: insert a subtle page marker so answers can reference page numbers
            full_text_pages.append(f"[Page {page_num}]\n{text}")

    combined_text = "\n\n".join(full_text_pages)
    return chunk_document(
        combined_text,
        source_name=pdf_path,
        target_words=target_words,
        overlap_words=overlap_words
    )

def user_query(
        client: OpenAI
):
    user_query = input('Enter the query related to your document, that you want to know: ')
    query_embedding = get_embedding(client, user_query)
    return [query_embedding, user_query]


def get_user_input_doc_chunking(
        client: OpenAI,
        target_words: int = 500,
        overlap_words: int = 90
):
    file_name = input("Upload the input file to this location /Users/sachetwasti/ai-agents-dev/retrival_augmented_generation/docs, and provide file name: ")
    file_location = f"/Users/sachetwasti/ai-agents-dev/retrival_augmented_generation/docs{file_name}"
    chunked_document = []
    if file_name.find(".pdf") > 0:
        chunked_document = pdf_to_chunks(file_location)
    elif file_name.find(".txt") > 0:
        raw_text = ""
        with open(file_location, "r", encoding="utf-8") as f:
            raw_text = f.read()
        chunked_document = chunk_document(
            raw_text,
            source_name=file_location,
            target_words=target_words,
            overlap_words=overlap_words
        )
    chunking = prepare_chunks_to_vector_mapping(client, chunked_document)
    print("Completed chunking the document!")
    return chunking

def find_top_close_embeddings(
        doc_embedding: Dict,
        user_embed,
        top_k: int = 5,
        min_score = 0.35
):
    scored = []
    for cid, embedding in doc_embedding:
        score = float(np.dot(user_embed, embedding))
        if score >= min_score:
            scored.append((embedding, cid))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]

def ai_session(
        client: OpenAI
):
    msgs = []
    msgs.append({
        "role": "system",
        "content": "You are a Q&A supporter answer any user questions related to the text provided"
    })
    chunking = get_user_input_doc_chunking(client=client)
    user_embed = user_query(client)
    text_chunking = chunking['text_map']
    cids = find_top_close_embeddings(doc_embedding=chunking['embed_map'], user_embed=user_embed[0])
    joined_context = ""
    for cid in cids:
        joined_context.join("\n\n")
        joined_context.join(text_chunking[cid[1]])
    prompt = f"""
        Answer the question using the following information only
        Context: {joined_context},
        Question: {user_embed[1]}
    """

    msgs.append({
        "role": "user",
        "content": prompt
    })

    

