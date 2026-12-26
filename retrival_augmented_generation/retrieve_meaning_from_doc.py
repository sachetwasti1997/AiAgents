import fitz  # PyMuPDF
from typing import List, Dict
from document_splitter import chunk_document
from openai import OpenAI
from dotenv import load_dotenv
import numpy as np
from pathlib import Path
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
    indx = 0
    print(f"The total number of chunks to process: {len(chunked_document)}")
    for chunk in chunked_document: 
        print(f"Percentage Complete: {((indx+1)/len(chunked_document))*100}")    
        embedding = get_embedding(client, chunk['text'])
        chunked_document_embed[chunk['chunk_id']] = embedding
        chunked_document_text[chunk['chunk_id']] = chunk['text']
        indx += 1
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


def get_user_input_doc_chunking(
        client: OpenAI,
        target_words: int = 500,
        overlap_words: int = 90
):
    file_name = input("Upload the input file to this location /Users/swasti/AgenticAI/AiAgents/retrival_augmented_generation/docs/, and provide file name: ")
    project_dir = Path(__file__).resolve().parent
    file_location = f"{project_dir}/docs/{file_name}"
    # file_location = f"/Users/swasti/AgenticAI/AiAgents/retrival_augmented_generation/docs/{file_name}"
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

    # for val in chunked_document:
    #     print(f"ID: {val['chunk_id']}")
    #     print("TEXT: "+val['text'][:100]+"...")
    #     print(f"COUNT: {val['word_count']}")
    #     print("-"*40)

    chunking = prepare_chunks_to_vector_mapping(client, chunked_document)

    # text_chunking = chunking['text_map']
    # text_embedding = chunking['embed_map']

    # print(text_embedding[0][:100])

    print("Completed chunking the document!")
    return chunking

def find_top_close_embeddings(
        doc_embedding,
        user_embed,
        top_k: int = 5,
        min_score = 0.35
):
    scored = []
    # print(doc_embedding[0][:100])
    for cid, embedding in doc_embedding.items():
        # print(f"THE DOC EMBEDDING: {embedding[:10]}")
        score = float(np.dot(user_embed, embedding))
        # print(f"THE CID {cid}")
        if score >= min_score:
            # print(f"THE SCORE: {score}")
            scored.append((score, cid))
            # print(scored)
            # print(scored[1])

    scored.sort(key=lambda x: x[0], reverse=True)
    print(scored[:top_k])
    return scored[:top_k]

def ai_session(
        client: OpenAI
):
    msgs = []
    msgs.append({
        "role": "system",
        "content": "You are a Q&A supporter, answer any user questions related to the text provided"
    })
    quit_list = ['Q', 'q']
    while True:
        user_input = input("Enter 'Y/y' if you want to provide a new book for Q&A, or else enter Q/q to quit: ")
        if user_input in quit_list:
            break
        elif user_input in ['Y','y']:
            chunking = get_user_input_doc_chunking(client=client)
            text_chunking = chunking['text_map']
            text_embedding = chunking['embed_map']
            
            while True:
                user_input_query = input('Enter your query for this book or "Q/q" to quit: ')
                if user_input_query in quit_list:
                    return
                query_embedding = get_embedding(client, user_input_query)
                print(f"THE QUERY EMBEDDING: {query_embedding[:10]}")
                cids = find_top_close_embeddings(doc_embedding=text_embedding, user_embed=query_embedding)
                joined_context = ""
                print(f"The CIDs received {cids}")
                for cid in cids:
                    print(f"LOOKING CHUNK NUMBER: {text_chunking[cid[1]][:100]}")
                    joined_context += text_chunking[cid[1]]
                    joined_context += "\n\n"
                # print(joined_context)
                prompt = f"""
                    Answer the question using the following information only
                    Context: {joined_context},
                    Question: {user_input_query}
                """  
                msgs.append({
                        "role": "user",
                        "content": prompt
                })
                response = client.chat.completions.create(
                    model=os.getenv("MODEL"),
                    messages=msgs
                ).choices[0].message.content
                print(response)
                msgs.pop()
                print("-"*40)

if __name__ == '__main__':
    client = connect_client()
    ai_session(client)
    client.close()
    

