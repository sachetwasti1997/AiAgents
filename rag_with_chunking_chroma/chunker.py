def chunk_large_document(
    text: str,
    source: str,
    chunk_size: int = 500,
    overlap_size: int = 50
):
    words = text.split()
    chunks = {}
    start = 0
    indx = 0
    while start < len(words):
        end = chunk_size + start
        chunk_text = " ".join(words[start:end])
        chunk_id = f"chunk{str(indx)}"
        chunks[chunk_id] = {
            "chunk_text": chunk_text,
            "chunk_id": chunk_id,
            "size": end - start,
            "source": source
        }
        start += chunk_size - overlap_size
        indx += 1
    return chunks



if __name__ == "__main__":
    print(str(1)+"chunk")
    words = [1,2,3]
    print(words[0:100])