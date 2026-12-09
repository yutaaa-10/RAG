from pathlib import Path
import sys
from chunker import chunking
from file_loader import load_documents
from indexer import build_index, save_index


def main() -> None:
    """Build and save an index for the corpus."""
    corpus_path = Path("data/raw")
    index_path = Path("data/processed/index.json")

    try:
        documents = load_documents(corpus_path)
    except (FileNotFoundError, NotADirectoryError) as error:
        raise SystemExit(f"Error: {error}")

    chunks = chunking(documents)
    index = build_index(chunks)

    try:
        save_index(index, index_path)
    except OSError as error:
        raise SystemExit(f"Error saving index: {error}")

    print(f"Saved {len(index['sources'])} chunks to {index_path}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        raise SystemExit(130)