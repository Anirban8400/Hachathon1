"""Parse all files in a folder and store the results."""
from pathlib import Path

from .loader import get_hash, parse_file


def ingest_folder(folder, store, force=False):
    """Parse every new or changed file. Afterwards the store matches the folder.

    Returns a list of (file name, message). One bad file does not stop the others.
    """
    folder = Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder}")

    old = store.read_manifest()
    new = {}
    messages = []

    for path in sorted(p for p in folder.iterdir() if p.is_file()):
        name = path.name
        file_hash = get_hash(path.read_bytes())

        # Skip files that we already parsed and that did not change.
        done = old.get(name, {})
        if not force and done.get("status") == "ok" and done["hash"] == file_hash and store.path_of(name).exists():
            new[name] = done
            messages.append((name, "unchanged"))
            continue

        try:
            document = parse_file(path)
            store.save(document)
            new[name] = {"status": "ok", "hash": file_hash}
            messages.append((name, f"parsed, {len(document.sections)} sections"))
        except Exception as error:  # a broken file can fail in many ways
            store.delete(name)  # do not keep an old version of a file we cannot read
            new[name] = {"status": "error", "hash": file_hash, "error": str(error)}
            messages.append((name, f"ERROR: {error}"))

    # Forget documents that are no longer in the folder.
    for name in old.keys() - new.keys():
        store.delete(name)
        messages.append((name, "removed"))

    store.write_manifest(new)
    return messages
