from pathlib import Path
from file_loader import load_documents
from chunker import chunking


def main() -> None:

    path = Path("data/raw")
    try:
        documents = load_documents(path)
    except (FileNotFoundError, NotADirectoryError) as error:
        raise SystemExit(f"Error: {error}")

    chunking(documents)


if __name__ == "__main__":
    main()
