"""Load a file, pick the right parser and return a Document."""
import hashlib
from pathlib import Path

from .metadata import find_metadata
from .models import Document
from .parsers import PARSERS


def get_hash(content):
    """A fingerprint of the content. It changes when the file changes."""
    return hashlib.sha256(content).hexdigest()


def parse_file(path):
    """Parse one file. Raises ValueError with a clear message if that is not possible."""
    path = Path(path)
    extension = path.suffix.lower()
    if extension not in PARSERS:
        raise ValueError(f"unsupported format '{extension}', use one of: {', '.join(PARSERS)}")

    content = path.read_bytes()
    if not content.strip():
        raise ValueError("the file is empty")

    title, sections = PARSERS[extension](content)
    if not sections:
        raise ValueError("no text found in the file")

    return Document(
        file_name=path.name,
        format=extension.lstrip("."),
        title=title or path.stem,
        file_hash=get_hash(content),
        sections=sections,
        **find_metadata(sections),
    )
