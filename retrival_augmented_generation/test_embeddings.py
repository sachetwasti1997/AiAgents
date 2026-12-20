from agent_tools import read_text_file
from openai import OpenAI
from dotenv import load_dotenv
#allows  to load environment variables from a .env file

import os

load_dotenv() #loads everything from .env file to the python programme

def connect_client():
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    print(api_key, base_url)
    client = OpenAI(
        base_url=base_url,
        api_key=api_key
    )
    return client

def embedding_runner(client: OpenAI):
    response = client.embeddings.create(
        model = os.getenv("EMBED_MODEL"),
        input = "Python is a programming language"
    )

    embedding = response.data[0].embedding
    print(type(embedding))
    print(len(embedding))
    print(embedding)

if __name__ == '__main__':
    client = connect_client()
    embedding_runner(client=client)