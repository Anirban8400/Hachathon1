"""Parse the documents and split them into chunks.

    python main.py                    parse new and changed files in data_v2/raw
    python main.py --folder my_docs   use another folder
    python main.py --force            parse everything again
"""
import argparse

from docqa.chunker import chunk_document
from docqa.ingest import ingest_folder
from docqa.store import DocumentStore


def main():
    options = argparse.ArgumentParser(description="Parse and chunk the documents")
    options.add_argument("--folder", default="data_v2/raw")
    options.add_argument("--force", action="store_true", help="also parse files that did not change")
    args = options.parse_args()

    store = DocumentStore()
    for file_name, message in ingest_folder(args.folder, store, args.force):
        print(f"{file_name:40} {message}")

    chunks = [chunk for document in store.load_all() for chunk in chunk_document(document)]
    store.save_chunks(chunks)
    print(f"\n{len(chunks)} chunks saved to {store.chunks_path}")


if __name__ == "__main__":
    main()
