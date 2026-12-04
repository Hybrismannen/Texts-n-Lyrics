#!/usr/bin/env python3
"""Per-work rights notice: metadata only, never modify originals or readable copies."""
import argparse
import re
from pathlib import Path
from repo_ref import REF, BLOB_BASE, TREE_BASE, RAW_BASE
ROOT=Path(__file__).resolve().parents[1]
MARKER="<!-- rights-notice:v1 -->"
END="<!-- /rights-notice -->"
STAMP="AUTHOR LOCK · LINUS FAST ONLY · ORIGINALTEXT LÅST"
LOCK_TEXT="Ingen ändring av ord, stavning, interpunktion, radbrytning, struktur, titel eller litterär formulering, genom AI eller människa, får införas som auktoriserad text utan Linus Fasts uttryckliga, versionsspecifika godkännande. Analys och ändringsförslag hålls åtskilda från originalet. Låset är en styrregel; teknisk verkställighet beror på aktiverad granskningsgrind och branch protection."
LOCK_LINK="[Author Lock – ändringsprotokoll](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+REF+"/AUTHOR-LOCK.md)"
HEAD="© Linus Fast. Alla rättigheter förbehållna / All rights reserved."
BODY="Linus Fast är upphovsperson och rättighetsinnehavare till sin egen litterära text enligt författardeklarationen den 2 december 2026. Ingen generell licens för kopiering, återpublicering, bearbetning, översättning, kommersiell användning eller AI-träning upplåts. Rätten till exemplarframställning för text- och datautvinning förbehålls i den mån lagen medger. Lagstadgade undantag, gällande avtal och bindande plattformsvillkor respekteras. Tredjepartsmaterial omfattas inte."
LINKS="[Fullständig rättighetsdeklaration](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+REF+"/COPYRIGHT.md) · [HARP – författarintyg](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+REF+"/harp/AUTHORSHIP-AND-RIGHTS.json)."
CAVEATS={
  "pending": "_Deklarationen avser författarens eget verk; fulltext visas inte här och titel-/versionsidentiteten kan behöva kontrolleras._",
  "editorial": "_Deklarationen avser författarens egen ursprungliga text, inte en obestyrkt redaktionell transkription eller AI-genererat tillägg._",
  "excerpt": "_Deklarationen avser författarens egna litterära formuleringar, inte citerat tredjepartsmaterial._"
}
def notice(scope="text"):
    return "\n\n".join(["## Rättighetsdeklaration",MARKER+"\n**"+HEAD+"**",BODY,"**"+STAMP+"**",LOCK_TEXT,LOCK_LINK,LINKS]+([CAVEATS[scope]] if scope in CAVEATS else []))+"\n"+END

def outside_headings(raw):
    active=None
    pos=0
    out=[]
    for line in raw.splitlines(keepends=True):
        m=re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$",line.rstrip("\r\n"))
        if m:
            token,rest=m.groups()
            if active is None:active=token
            elif token[0]==active[0] and len(token)>=len(active) and not rest.strip():active=None
        elif active is None and line.startswith("#"):
            out.append((pos,line.strip()))
        pos+=len(line)
    return out

def apply(raw,family):
    hs=outside_headings(raw)
    existing=next((p for p,h in hs if h=="## Rättighetsdeklaration"),None)
    if existing is not None:
        end=raw.find(END,existing)
        if end<0:raise ValueError("Unmanaged rights declaration")
        old=raw[existing:end+len(END)]
        scope=next((k for k,v in CAVEATS.items() if v in old),"text")
        return raw[:existing]+notice(scope)+raw[end+len(END):]
    if family=="hem":
        end=next((p for p,h in hs if h=="## Metadata"),None)
        if end is None:raise ValueError("Missing metadata heading")
        start=next((p for p,h in hs if h=="## Texten"),end)
        intro=raw[:start]
        scope="editorial" if "Redaktionell transkription" in intro else "pending" if any(s in intro for s in ("fulltext ännu ej inhämtad","ej publicerad här","individuella deltexter")) else "text"
        return raw[:end]+notice(scope)+"\n\n"+raw[end:]
    scope="editorial" if family=="redaktionella" else "pending" if family=="referenser" else "excerpt"
    return raw+("" if raw.endswith("\n\n") else "\n" if raw.endswith("\n") else "\n\n")+notice(scope)+"\n"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    total=0;changed=[]
    for family in ("hem","verk","delverk","referenser","redaktionella"):
        for p in sorted((ROOT/"wiki"/family).glob("*.md")):
            raw=p.read_bytes().decode("utf-8")
            updated=apply(raw,family)
            total+=1
            if updated!=raw:
                changed.append(str(p.relative_to(ROOT)))
                if not args.check:p.write_bytes(updated.encode("utf-8"))
    print(f"Rights notices: {total} pages, {len(changed)} missing or added")
    if args.check and changed:raise SystemExit("Missing declarations: "+", ".join(changed[:10]))
if __name__=="__main__":main()
