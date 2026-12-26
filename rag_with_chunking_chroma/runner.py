from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
import pymupdf

from chunker import chunk_large_document
from embeddings import create_embedding, create_text_embedding
from similarity import hybrid_semantic_keyword_search, keyword_score_chroma, calculate_combined_score
from relevance_determiner import re_ranker
from ai_response_fetch import get_response
from chroma_store import connect_chroma_client, save_chunks, search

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

def llm_query(client: OpenAI, query: str, results, openai_model: str):
    combined_results = ""
    # print(results)
    for res in results:
        # print(res)
        combined_results += res['text']
        combined_results += "\n\n"
    # print(combined_results)
    prompt = f"""
                        Answer the question using the following information only, use as many details that answers users Question
                        Context: {combined_results},
                        Question: {query}
    """ 
    role_queries = {}
    role_queries["user"] = prompt
    res = get_response(client, openai_model, role_queries, 0)
    return res


def read_pdf(location: str):
    full_text_pages = []
    with pymupdf.open(location) as doc:
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            if text:
                # Optional: insert a subtle page marker so answers can reference page numbers
                full_text_pages.append(f"[Page {page_num}]\n{text}")
    combined_text = "\n\n".join(full_text_pages)
    return chunk_large_document(
        combined_text,
        location
    )

def read_txt(location: str):
    raw_text = ""
    with open(location, "r", encoding="utf-8") as f:
        raw_text = f.read()
    return chunk_large_document(
        raw_text,
        location
    )

def create_embeddings_and_save(client: OpenAI, book: str,book_location:str, collection_name: str, chroma_client):
    chunks = {}
    if book.find(".pdf") > 0 or book.find(".PDF") > 0:
            chunks = read_pdf(book_location)
    elif book.find(".txt") > 0 or book.find(".TXT") > 0:
            chunks = read_txt(book_location)
    embedding_model = os.getenv("EMBED_MODEL")
    
    # print(chunks )
    embeddings = create_embedding(chunks, client, embedding_model)
       
    save_chunks(chunk=chunks, embedding=embeddings, collection_name=collection_name, client=chroma_client)

def get_user_input_create_embedding(client: OpenAI):

    print("This AI model supports Q&A for the books that you uploaded!")
    book = input("Upload your book into this location, /Users/swasti/AgenticAI/AiAgents/rag_with_chunking/docs, and enter its name: ")
    project_dir = Path(__file__).resolve().parent
    book_location = f"{project_dir}/docs/{book}"
    collection_name = f"book_{book}"
    
    chroma_client = connect_chroma_client()
    existing_collections = [col.name for col in chroma_client.list_collections()]

    collection_exist = False

    if collection_name in existing_collections:
        collection_exist = True

    embedding_model = os.getenv("EMBED_MODEL")
    openai_model = os.getenv("MODEL")

    if not collection_exist:
        create_embeddings_and_save(client=client, book=book, book_location=book_location, collection_name=collection_name, chroma_client=chroma_client)

    while True:
        continue_chat = input("Enter Y/y to continue or Q/q to exit: ")
        if continue_chat in ['Q', 'q']:
            break      
        user_qa = input("Enter the query that you want to search for: ")
        # ---------------------------------------------------------------------------------
        # hybrid_result = hybrid_semantic_keyword_search(client=client, embedding_model=embedding_model, query=user_qa, chunk_text=chunks, chunk_embedding=embeddings)
        # rerank_result = re_ranker(model_openai=openai_model, client=client, query=user_qa, candidates=hybrid_result)
        # print(f"THIS IS THERE {hybrid_result   }")
        # print("--"*40)
        # print(llm_query(client, user_qa, hybrid_result, openai_model))
        # ---------------------------------------------------------------------------------
        query_embedding = create_text_embedding(user_qa, client, embedding_model)
        semantic_result = search(query_embedding, chroma_client, collection_name)
        candidates = []
        documents = semantic_result["documents"][0]
        ids = semantic_result["ids"][0]
        distances = semantic_result["distances"][0]
        for i in range(len(documents)):
            text = documents[i]
            id_chunk = ids[i]
            distance = distances[i]
            s_score = 1 / (1+distance)
            k_score = keyword_score_chroma(user_qa, text)
            c_score = calculate_combined_score(k_score, s_score)
            if c_score > 0.45:
                candidates.append(
                            {
                                "c_id": id_chunk,
                                "text": text, 
                                "c_score": c_score, 
                                "k_score": k_score,
                                "s_score": s_score
                            }
                    )
        candidates = sorted(candidates, key=lambda item: item["s_score"], reverse=True)
        # for candidate in candidates:
        #     print("----"*40)
        #     print(candidate)
        #     print("----"*40)
        # candidates = re_ranker(model_openai=openai_model, client=client, query=user_qa, candidates=candidates)
        print(llm_query(client=client, query=user_qa, results=candidates, openai_model=openai_model))


if __name__ == "__main__":
    client = connect_client()
    get_user_input_create_embedding(client)
    client.close()