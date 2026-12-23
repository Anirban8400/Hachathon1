"""Parse the documents, split them into chunks and update the search index.

    python main.py                    parse new and changed files in data_v2/raw
    python main.py --folder my_docs   use another folder
    python main.py --force            parse everything again
"""
import argparse

from docqa import config
from docqa.chunker import chunk_document
from docqa.indexer import SearchIndex
from docqa.ingest import ingest_folder
from docqa.store import DocumentStore


def main():
    options = argparse.ArgumentParser(description="Parse, chunk and index the documents")
    options.add_argument("--folder", default=config.DOCUMENTS_FOLDER)
    options.add_argument("--force", action="store_true", help="also parse files that did not change")
    args = options.parse_args()

    store = DocumentStore()
    for file_name, message in ingest_folder(args.folder, store, args.force):
        print(f"{file_name:40} {message}")

    chunks = [chunk for document in store.load_all() for chunk in chunk_document(document)]
    store.save_chunks(chunks)
    print(f"\n{len(chunks)} chunks saved to {store.chunks_path}\n")

    added, removed = SearchIndex().update(chunks)
    print(f"Search index is up to date: {added} chunks added, {removed} removed")
    if added:
        print("New chunks can take up to a minute to show up in searches")


if __name__ == "__main__":
    main()
