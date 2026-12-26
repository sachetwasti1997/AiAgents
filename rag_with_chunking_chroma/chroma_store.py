import chromadb
from chromadb.config import Settings

def connect_chroma_client():
    client = chromadb.PersistentClient(
        path="/Volumes/sachets_ssd/swasti/chroma"
    )
    return client

if __name__ == '__main__':
    client = connect_chroma_client()
    client.clear_system_cache()