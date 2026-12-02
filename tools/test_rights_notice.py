import unittest
from rights_notice import apply,notice,outside_headings,MARKER
class RightsTest(unittest.TestCase):
    def test_preserve_text(self):
        raw="# Titel\n\n## Texten\n\n````text\nmin dikt\n## Metadata\n## Rättighetsdeklaration\n````\n\n## Metadata\n"
        out=apply(raw,"hem")
        self.assertEqual(out.replace(notice()+"\n\n",""),raw)
        self.assertEqual(apply(out,"hem"),out)
        self.assertEqual(out.count(MARKER),1)
    def test_qualify(self):
        for label,needle in [("Redaktionell transkription","inte en obestyrkt"),("fulltext ännu ej inhämtad","fulltext visas inte här")]:
            raw="# Titel\n\n> "+label+"\n\n## Texten\n\n## Metadata\n"
            self.assertIn(needle,apply(raw,"hem"))
    def test_other(self):
        for f in ("verk","delverk","referenser","redaktionella"):
            out=apply("# Titel\n\nText\n",f)
            self.assertIn(MARKER,out)
            self.assertEqual(out,apply(out,f))
if __name__=="__main__":unittest.main()
