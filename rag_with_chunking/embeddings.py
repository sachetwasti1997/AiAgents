from openai import OpenAI

def create_embedding(chunks, client: OpenAI, embedding_model: str):
    embeddings = {}
    print(f"The total chunks in book to read: {len(chunks)}")
    indx = 1
    for key, chunk in chunks.items():
        print(f"Reading chunk number {indx}")
        embed = client.embeddings.create(
            model= embedding_model,
            input=chunk["chunk_text"]
        )
        embeddings[key] = embed.data[0].embedding
        indx += 1
    return embeddings

def create_text_embedding(text: str, client: OpenAI, embedding_model: str):
    embed = client.embeddings.create(
        model=embedding_model,
        input=text
    )
    return embed.data[0].embedding