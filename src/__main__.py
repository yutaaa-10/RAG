from pathlib import Path
import sys
from .chunker import chunking
from .file_loader import load_documents, load_index
from .indexer import build_index, save_index, tokenize
from fire import  Fire


def index(max_chunk_size: int = 2000) -> None:
    """Build and save the search index."""
    if type(max_chunk_size) is not int or not 1 <= max_chunk_size <= 2000:
        raise SystemExit(
            "--max_chunk_size must be an integer between 1 and 2000.\n"
            "Example: python3 -m src index --max_chunk_size 1500"
        )

    corpus_path = Path("data/raw")
    index_path = Path("data/processed/index.json")

    try:
        documents = load_documents(corpus_path)
        chunks = chunking(documents, max_chars=max_chunk_size)
        index = build_index(chunks)
        save_index(index, index_path)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Error: {error}") from error

    print("complete after index")


def search(query: str = "", k: int = 5) -> None:
    if not query.strip():
        raise SystemExit("Query must not be empty.")
    if type(k) is not int or k <= 0:
        raise SystemExit("--k must be a positive integer.")

    query_tokens = tokenize(query)
    if not query_tokens:
        raise SystemExit("Query contains no searchable tokens.")

    index_path = Path("data/processed/index.json")
    index_data = load_index(index_path)





if __name__ == "__main__":
    try:
        Fire({"index":index, "search": search})
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        raise SystemExit(130)
