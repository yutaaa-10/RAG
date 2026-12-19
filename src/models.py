from pydantic import BaseModel
from typing import TypedDict

class IndexData(TypedDict):
    """Data written to the JSON index."""

    postings: dict[str, dict[int, int]]
    chunk_lengths: list[int]
    sources: list[dict[str, str | int]]


class Document(BaseModel):
    file_path: str
    file_type: str
    content: str


class Chunk(BaseModel):
    chunk_id: int
    file_path: str
    file_type: str
    content: str
    first_character_index: int
    last_character_index: int
