"""Published department guides, bundled locally so browsing needs no external API."""

import json
from pathlib import Path


def load_guides(university):
    path = Path(__file__).with_name(f"{university}.json")
    with path.open(encoding="utf-8") as source:
        return json.load(source)
