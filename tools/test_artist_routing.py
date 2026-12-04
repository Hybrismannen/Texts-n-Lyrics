#!/usr/bin/env python3
from artist_routing import route
EMPTY={"performer_ids":[],"tentative_performer_ids":[],"attribution_evidence":[],"archival_author":"linus-fast","author_verification":"not_independently_verified"}
def check(t,expected,rule):
    a=route("originals/other/test.txt","test",t,EMPTY)
    assert a["publication_credit_id"]==expected,a
    assert a["identity_routing"]["rule"]==rule,a
check("#Lyrics\nMi seh yuh haffi mek di riddim gwaan\nWe have the time and the sound", "daddy-ferma","DF-PAT-LYR")
check("#Lyrics\nI have the time and you have the world with me, yuh know", "daddy-ferma","DF-EN-PAT-LYR")
check("#Lyrics\nJag är här och du är där och vi har det som vi vill, yuh", "lyrical-bonde","LB-SV-PAT-LYR")
check("#Poesi\nJag är här och du är där, yuh", "linus-fast","LF-POESI-PAT")
check("#Lyrics\nThe wind and the world and the time we have",None,None)
check("#Poesi #Lyrics\nJag är här och du är där",None,None)
print("PASS: author-directed artist routing cases")
