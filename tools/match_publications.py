#!/usr/bin/env python3
"""Discovery-only search over Publication Library; no manuscript reads or sends."""
import argparse
import json
from pathlib import Path

def search(rows, genre=None, query=None, primary=False):
    terms = (query or "").casefold().split()
    out = []
    for row in rows:
        if primary and row["evidence_level"] != "primary_profile":
            continue
        if genre and genre not in row["genres"]:
            continue
        hay = " ".join([row["name"], row["editorial_focus"], row["region"], *row["genres"]]).casefold()
        if terms and not all(term in hay for term in terms):
            continue
        out.append(row)
    return sorted(out, key=lambda x: (x["evidence_level"] != "primary_profile", x["name"].casefold()))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--genre")
    parser.add_argument("--query")
    parser.add_argument("--primary", action="store_true")
    parser.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "publication-library" / "publications.json"
    rows = json.loads(path.read_text(encoding="utf-8"))["publications"]
    matches = search(rows, args.genre, args.query, args.primary)
    print(f"{len(matches)} discovery candidates; NOT cleared for submission.")
    for row in matches[:max(0,args.limit)]:
        print(f'{row["name"]} | {row["region"]} | {row["evidence_level"]} | HOLD: verify rules | {row["guidelines_url"] or ",".join(row["source_ids"])}')

if __name__ == "__main__":
    main()
