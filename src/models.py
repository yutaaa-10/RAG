from pydantic import BaseModel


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
