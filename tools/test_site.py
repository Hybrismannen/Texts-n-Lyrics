#!/usr/bin/env python3
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
htmls=list((root/"docs").rglob("*.html"))
assert len(htmls)>=17
assert (root/"docs"/"homes.html").exists()
assert (root/"docs"/"data"/"work_homes.json").exists()
for p in htmls:
    text=p.read_text(encoding="utf-8")
    assert 'id="app"' in text
    rootdir="../" if "artists" in p.parts else ""
    assert f'src="{rootdir}assets/app.js"' in text
    assert (p.parent/rootdir/"assets"/"app.js").exists()
    assert (p.parent/rootdir/"assets"/"style.css").exists()
assert (root/"docs"/"data"/"atlas.json").exists()
js=(root/"docs"/"assets"/"app.js").read_text(encoding="utf-8")
assert 'function homes()' in js and 'load("work_homes.json")' in js
import json
h=json.loads((root/"docs"/"data"/"work_homes.json").read_text(encoding="utf-8"))
assert h["homes"]==len(h["works"])
assert h["status_counts"]["source_available"]==len(json.loads((root/"docs"/"data"/"atlas.json").read_text(encoding="utf-8"))["documents"])
assert all(x.get("url") and x.get("page") for x in h["works"])
print(f"PASS: {len(htmls)} HTML dashboard entrypoints, resolved script/stylesheet and atlas data")
