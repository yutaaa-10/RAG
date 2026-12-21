from pathlib import Path
from .models import Document
import json
from typing import Any

SUPPORTED_EXTENSIONS = {".py", ".md", ".txt"}
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# PATHが存在するか、ディレクトリがあるか


def validate_directory(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Path does not exists: {path}")
    if not path.is_dir():
        raise NotADirectoryError(f"Path is not directory: {path}")

# PATHの下のディレクトリやファイルを読み込む


def discover_files(path: Path) -> list[Path]:
    files: list[Path] = []
    for file_path in path.rglob("*"):
        if file_path.is_file() and file_path.suffix in SUPPORTED_EXTENSIONS:
            files.append(file_path)
        # else:
        #     print("other than that")
    return files

# 各ファイルの内容を読み込みDocumentクラスへ


def read_document(file_path: Path) -> Document:
    try:
        with file_path.open("r", encoding="utf-8", newline="") as file:
            content = file.read()
    except UnicodeDecodeError as error:
        raise ValueError(f"File is not valid UTF-8: {file_path}") from error

    return Document(
        file_path=file_path.resolve().relative_to(PROJECT_ROOT).as_posix(),
        file_type=file_path.suffix,
        content=content,
    )


def load_documents(path: Path) -> list[Document]:
    validate_directory(path)
    files = discover_files(path)

    documents: list[Document] = []
    for file_path in files:
        document = read_document(file_path)
        documents.append(document)
    return documents


def load_index(index_path: Path) -> dict[str, Any]:
    try:
        with index_path.open("r", encoding="utf-8") as file:
            index_data: dict[str, Any] = json.load(file)
    except FileNotFoundError as error:
        raise SystemExit(
            "Index not found. Run the index command first.") from error
    except json.JSONDecodeError as error:
        raise SystemExit("The index file contains invalid JSON.") from error

    return index_data
