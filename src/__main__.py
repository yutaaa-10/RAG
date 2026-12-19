import sys
from .indexer import index_corpus
from fire import  Fire
from .searcher import search_index

def index(max_chunk_size: int = 2000) -> None:
    """Build and save the search index."""
    if type(max_chunk_size) is not int or not 1 <= max_chunk_size <= 2000:
        raise SystemExit(
            "--max_chunk_size must be an integer between 1 and 2000.\n"
            "Example: python3 -m src index --max_chunk_size 1500"
        )
    index_corpus(max_chunk_size)


def search(
        query: str = "",
        k: int = 5,
        save_path: str = "data/output/search_results/single_query.json"
    ) -> None:
    if not isinstance(query, str):
        raise SystemExit("Query must be a string.")
    if not query.strip():
        raise SystemExit("Query must not be empty.")
    if type(k) is not int or k <= 0:
        raise SystemExit("--k must be a positive integer.")
    search_index(query, k, save_path)


if __name__ == "__main__":
    try:
        Fire({"index":index, "search": search})
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        raise SystemExit(130)
