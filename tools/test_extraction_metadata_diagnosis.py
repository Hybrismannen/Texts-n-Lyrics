import unittest
from extraction_metadata_diagnosis import decode_property_string
class Tests(unittest.TestCase):
    def test_mac_roman_codepage(self):
        self.assertEqual(decode_property_string(bytes.fromhex("50 8c 00"),10000),"På")
    def test_windows_1252(self):
        self.assertEqual(decode_property_string(bytes.fromhex("50 e5 00"),1252),"På")
    def test_utf16(self):
        self.assertEqual(decode_property_string("På\0".encode("utf-16le"),1200),"På")
    def test_unknown_encoding_is_not_silently_normalized(self):
        with self.assertRaises(LookupError):decode_property_string(b"abc",99999)
if __name__=="__main__":unittest.main()
