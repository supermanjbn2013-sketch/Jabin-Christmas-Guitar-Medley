#!/usr/bin/env python3
"""Combine the verified seed melodies with the additional imported carols."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--base", type=Path, required=True)
parser.add_argument("--extra", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()

base = json.loads(args.base.read_text(encoding="utf-8"))
extra = json.loads(args.extra.read_text(encoding="utf-8"))
existing = {song["title"].casefold() for song in base.get("songs", [])}
for song in extra.get("songs", []):
    if song["title"].casefold() not in existing:
        base.setdefault("songs", []).append(song)
        existing.add(song["title"].casefold())
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps(base, indent=2) + "\n", encoding="utf-8")
print(f"Combined {len(base['songs'])} carols for preview.")
