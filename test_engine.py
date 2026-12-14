import unittest
from engine import fm_to_unicode, unicode_to_fm, sinhala_suggestions


class FmCodecTest(unittest.TestCase):
    def test_common_words(self):
        for raw, expected in [("isxy,", "සිංහල"), ("fmd;", "පොත"),
                              ("f.a", "ගේ"), ("wd", "ආ"), (",xldj", "ලංකාව")]:
            with self.subTest(raw=raw):
                self.assertEqual(fm_to_unicode(raw), expected)
                self.assertEqual(unicode_to_fm(expected), raw)

    def test_unsupported_character(self):
        self.assertIsNone(unicode_to_fm("ඤ"))

    def test_replacement(self):
        self.assertEqual(sinhala_suggestions("සිංහ", {"සිංහල"}), (
            False, [("සිංහල", "isxy,")],
        ))
