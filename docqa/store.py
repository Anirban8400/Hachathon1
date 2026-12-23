"""Save parsed documents as JSON and read them back.

storage/
    manifest.json              which files were processed, and any errors
    parsed/<file name>.json    one file per document
"""
import json
from dataclasses import asdict
from pathlib import Path

from .models import Block, Document, Section


class DocumentStore:
    def __init__(self, folder="storage"):
        self.parsed_folder = Path(folder) / "parsed"
        self.manifest_path = Path(folder) / "manifest.json"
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


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
