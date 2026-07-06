import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rag.parse import parse_document
from app.rag.chunker import chunk_document


def main():
    path = Path(sys.argv[1])
    doc = parse_document(path)
    chunks = chunk_document(doc)
    tokens = [c.chunk_tokens for c in chunks]

    print(f"✓ {path.name} → {len(chunks)} chunks")
    print(f"  tokens: min={min(tokens)}, max={max(tokens)}, avg={sum(tokens)//len(tokens)}")
    for c in chunks[:5]:
        print(f"  [{c.chunk_index}] {c.chunk_tokens}tok | {c.text}...")


if __name__ == "__main__":
    main()
