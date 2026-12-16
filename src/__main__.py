from pathlib import Path
import sys
from .chunker import chunking
from .file_loader import load_documents, load_index
from .indexer import build_index, save_index, tokenize
from fire import  Fire
from math import log1p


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

    chunk_lengths = index_data["chunk_lengths"]
    total_chunks = len(chunk_lengths)
    if total_chunks == 0:
        raise SystemExit("The index contains no chunks.")

    average_chunk_length = sum(chunk_lengths) / total_chunks

    postings = index_data["postings"]
    sources = index_data["sources"]
    scores: dict[int, float] = {}
    k1 = 1.2
    b = 0.75

    for token in dict.fromkeys(query_tokens):
        token_postings = postings.get(token, {})
        document_frequency = len(token_postings)
        if document_frequency == 0:
            continue

        idf = log1p(
            (total_chunks - document_frequency + 0.5)
            / (document_frequency + 0.5)
        )

        for chunk_id, term_frequency in token_postings.items():
            index_id = int(chunk_id)
            chunk_length = chunk_lengths[index_id]
            length_factor = 1 - b + b * chunk_length / average_chunk_length

            term_score = idf * (
                term_frequency * (k1 + 1)
                / (term_frequency + k1 * length_factor)
            )
            scores[index_id] = scores.get(index_id, 0.0) + term_score

    top_ids = sorted(
        scores,
        key=lambda index_id: (-scores[index_id], index_id),
    )[:k]

    for index_id in top_ids:
        source = sources[index_id]
        start = source["first_character_index"]
        end = source["last_character_index"]
        print(f"{scores[index_id]:.3f}  {source['file_path']} [{start}, {end}]")




if __name__ == "__main__":
    try:
        Fire({"index":index, "search": search})
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        raise SystemExit(130)
