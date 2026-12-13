import os


def load_chunks(filepath: str = "coding_standards.md") -> list[str]:
    """Load markdown file and split it into section chunks."""
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    chunks = [part.strip() for part in text.split("## ") if part.strip()]
    return chunks[1:] if len(chunks) > 1 else chunks


def retrieve_rules(query: str, top_k: int = 2) -> str:
    """Find the most relevant coding rule chunks for a given query."""
    chunks = load_chunks()
    query_words = set(query.lower().split())

    scored = []
    for chunk in chunks:
        chunk_words = set(chunk.lower().split())
        score = len(query_words & chunk_words)
        scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    best = [chunk for _, chunk in scored[:top_k]]
    return "\n\n".join(best)


if __name__ == "__main__":
    print(retrieve_rules("write pytest unit tests and validate errors"))