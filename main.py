"""Parse the documents.

    python main.py                    parse new and changed files in data_v2/raw
    python main.py --folder my_docs   use another folder
    python main.py --force            parse everything again
"""
import argparse

from docqa.ingest import ingest_folder
from docqa.store import DocumentStore


def main():
    options = argparse.ArgumentParser(description="Parse the documents")
    options.add_argument("--folder", default="data_v2/raw")
    options.add_argument("--force", action="store_true", help="also parse files that did not change")
    args = options.parse_args()

    for file_name, message in ingest_folder(args.folder, DocumentStore(), args.force):
        print(f"{file_name:40} {message}")


if __name__ == "__main__":
    main()
