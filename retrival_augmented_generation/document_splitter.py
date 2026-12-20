import re
from typing import List, Dict

def chunk_document(
    text: str,
    source_name: str = "document",
    target_words: int = 500,
    overlap_words: int = 90
) -> List[Dict]:
    """
    Splits text into ~500-word chunks with ~90-word overlap,
    respecting paragraph and sentence boundaries.
    """
    # 1. Normalize line endings and split into non-empty paragraphs
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]

    # 2. Break any giant single paragraph (> target_words) into individual sentences
    units: List[str] = []
    for para in paragraphs:
        if len(para.split()) <= target_words:
            units.append(para)
        else:
            sentences = re.split(r"(?<=[.!?])\s+", para)
            units.extend(s.strip() for s in sentences if s.strip())

    # 3. Pack units into chunks with trailing overlap
    chunks: List[Dict] = []
    current_units: List[str] = []
    current_word_count = 0

    for unit in units:
        unit_words = len(unit.split())

        # Flush current chunk if adding this unit exceeds target_words
        if current_units and (current_word_count + unit_words > target_words):
            chunk_text = "\n\n".join(current_units)
            chunks.append({
                "chunk_id": len(chunks),
                "source": source_name,
                "word_count": current_word_count,
                "text": chunk_text
            })

            # Keep trailing units up to ~overlap_words for the next chunk
            overlap_units: List[str] = []
            overlap_count = 0
            for prev_unit in reversed(current_units):
                w = len(prev_unit.split())
                if overlap_count + w <= overlap_words or not overlap_units:
                    overlap_units.insert(0, prev_unit)
                    overlap_count += w
                else:
                    break

            current_units = overlap_units
            current_word_count = overlap_count

        current_units.append(unit)
        current_word_count += unit_words

    # Add the final remaining chunk
    if current_units:
        chunks.append({
            "chunk_id": len(chunks),
            "source": source_name,
            "word_count": current_word_count,
            "text": "\n\n".join(current_units)
        })

    return chunks


# --- Example Usage ---
if __name__ == "__main__":
    with open("/Users/sachetwasti/ai-agents-dev/retrival_augmented_generation/docs/notes.txt", "r", encoding="utf-8") as f:
        raw_text = f.read()

    doc_chunks = chunk_document(raw_text, source_name="notes.txt")
    print(f"Created {len(doc_chunks)} chunks.")
    # print(doc_chunks[0])
    for val in doc_chunks:
        print(f"ID: {val['chunk_id']}")
        print("TEXT: "+val['text'][:100]+"...")
        print(f"COUNT: {val['word_count']}")
        print("-"*40)
