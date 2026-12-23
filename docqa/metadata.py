"""Find the version, date and environment that a document states about itself.

Documents normally have a line like this near the top:

    Version: 2.0 | Effective: 2026-03-01 | Environment: Production
"""
import re

from .models import UNKNOWN

PATTERNS = {
    "version": r"\bVersion:\s*v?(\d+(?:\.\d+)*)",
    "date": r"\b(?:Effective date|Effective|Released|Last updated|Date):\s*(\d{4}-\d{2}-\d{2})",
    "environment": r"\bEnvironment:\s*(\w+)",
}


def find_metadata(sections):
    """Return version, date and environment. Missing values are "unknown", never a guess."""
    # Only read the text before the first heading. A version that is mentioned
    # later in the document may belong to something else.
    text = "\n".join(block.text for section in sections if section.path == "Introduction"
                     for block in section.blocks)

    result = {}
    for name, pattern in PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        result[name] = match.group(1).lower() if match else UNKNOWN
    return result
