import chromadb
from chromadb.config import Settings

def connect_chroma_client():
    client = chromadb.PersistentClient(
        path="/Volumes/sachets_ssd/swasti/chroma"
    )
    return client

def save_chunks(chunk, embedding, collection_name: str, client):
    collection = client.get_or_create_collection(
            name=collection_name
    )
    document = []
    embeddings = []
    ids = []
    metadatas = []

    for key, value in chunk.items():
        document.append(value["chunk_text"])
        embeddings.append(embedding[key])
        ids.append(key)
        metadatas.append({
            "source": value["source"],
            "size": value["size"]
        })
        collection.upsert(
            ids=ids,
            documents=document,
            embeddings=embeddings,
            metadatas=metadatas
        )

def search(
    query_embedding,
    client,
    collection_name,
    top_k: int = 5
):
    collection = client.get_collection(
        name=collection_name
    )
    return collection.query(
        query_embeddings = [
            query_embedding
        ],
        n_results = top_k
    )
    