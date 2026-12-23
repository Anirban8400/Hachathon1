"""Save parsed documents as JSON and read them back.

storage/
    manifest.json              which files were processed, and any errors
    parsed/<file name>.json    one file per document
    chunks.jsonl               all chunks, one per line
"""
import json
from dataclasses import asdict
from pathlib import Path

from .models import Block, Chunk, Document, Section


class DocumentStore:
    def __init__(self, folder="storage"):
        self.parsed_folder = Path(folder) / "parsed"
        self.manifest_path = Path(folder) / "manifest.json"
        self.chunks_path = Path(folder) / "chunks.jsonl"
        self.parsed_folder.mkdir(parents=True, exist_ok=True)

    def path_of(self, file_name):
        return self.parsed_folder / f"{file_name}.json"

    def save(self, document):
        write_json(self.path_of(document.file_name), asdict(document))

    def load(self, file_name):
        data = json.loads(self.path_of(file_name).read_text(encoding="utf-8"))
        sections = [Section(s["path"], s["anchor"], [Block(**b) for b in s["blocks"]])
                    for s in data.pop("sections")]
        return Document(**data, sections=sections)

    def load_all(self):
        """Return every document that was parsed without an error."""
        return [self.load(name) for name, entry in self.read_manifest().items() if entry["status"] == "ok"]

    def delete(self, file_name):
        self.path_of(file_name).unlink(missing_ok=True)

    def read_manifest(self):
        if not self.manifest_path.exists():
            return {}
        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def write_manifest(self, manifest):
        write_json(self.manifest_path, manifest)

    def save_chunks(self, chunks):
        lines = [json.dumps(asdict(chunk), ensure_ascii=False) + "\n" for chunk in chunks]
        self.chunks_path.write_text("".join(lines), encoding="utf-8")

    def load_chunks(self):
        chunks = []
        with open(self.chunks_path, encoding="utf-8") as file:
            for line in file:
                data = json.loads(line)
                blocks = [Block(**block) for block in data.pop("blocks")]
                chunks.append(Chunk(**data, blocks=blocks))
        return chunks


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
