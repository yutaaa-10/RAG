from pathlib import Path
from file_loader import load_documents


def main() -> None:

	path = Path("data/raw")
	documents = load_documents(path)
	print(documents)


if __name__ == "__main__":
	main()
