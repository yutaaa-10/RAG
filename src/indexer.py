import json
import re
from collections import Counter
from pathlib import Path
from typing import TypedDict

from .models import Chunk



class IndexData(TypedDict):
    """Data written to the JSON index."""

    postings: dict[str, dict[int, int]]
    chunk_lengths: list[int]
    sources: list[dict[str, str | int]]

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def build_index(chunks: list[Chunk]) -> IndexData:
    """Build the search index and record each chunk's source."""
    #単語ごとに「どのチャンクに何回出たか」を記録
    postings: dict[str, dict[int, int]] = {}
    chunk_lengths: list[int] = []
    sources: list[dict[str, str | int]] = []

    for index_id, chunk in enumerate(chunks):
        tokens = tokenize(chunk.content)
        chunk_lengths.append(len(tokens))
        sources.append({
            "file_path": chunk.file_path,
            "first_character_index": chunk.first_character_index,
            "last_character_index": chunk.last_character_index,
        })

        for token, count in Counter(tokens).items():
            postings.setdefault(token, {})[index_id] = count

    return {
        "postings": postings,
        "chunk_lengths": chunk_lengths,
        "sources": sources,
    }


def save_index(index: IndexData, path: Path) -> None:
    """Write the index to a JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(index, file)
