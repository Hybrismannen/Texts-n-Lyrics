#!/usr/bin/env python3
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
htmls=list((root/"docs").rglob("*.html"))
assert len(htmls)>=16
for p in htmls:
    text=p.read_text(encoding="utf-8")
    assert 'id="app"' in text
    rootdir="../" if "artists" in p.parts else ""
    assert f'src="{rootdir}assets/app.js"' in text
    assert (p.parent/rootdir/"assets"/"app.js").exists()
    assert (p.parent/rootdir/"assets"/"style.css").exists()
assert (root/"docs"/"data"/"atlas.json").exists()
print(f"PASS: {len(htmls)} HTML dashboard entrypoints, resolved script/stylesheet and atlas data")
