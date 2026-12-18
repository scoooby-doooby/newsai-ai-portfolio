import unittest
from io import StringIO
from core.data_loader import load_csv, model_rows
from core.config import ROOT
from core.validators import ValidationError


class DataTests(unittest.TestCase):
    def test_sample(self):
        df, dropped = load_csv(ROOT/"data/headlines.csv")
        self.assertEqual((len(df),dropped),(133,3))
        self.assertTrue(df.headline_id.is_unique)

    def test_normalized_duplicate(self):
        df, n = load_csv(StringIO("headline,snippet,source,date\nLocal news,Text,Source,2026-01-01\n  LOCAL  NEWS,Text,Source,2026-01-01\n"))
        self.assertEqual((len(df),n),(1,1))

    def test_missing_column(self):
        with self.assertRaises(ValidationError):
            load_csv(StringIO("headline,date\nNews,2026-01-01"))

    def test_empty_file(self):
        with self.assertRaises(ValidationError):
            load_csv(StringIO(""))

    def test_no_rows(self):
        with self.assertRaises(ValidationError):
            load_csv(StringIO("headline,snippet,source,date\n"))

    def test_invalid_date(self):
        with self.assertRaises(ValidationError):
            load_csv(StringIO("headline,snippet,source,date\nNews,Text,Source,2026-02-30"))

    def test_empty_snippet(self):
        with self.assertRaises(ValidationError):
            load_csv(StringIO("headline,snippet,source,date\nNews,,Source,2026-01-01"))

    def test_privacy_payload(self):
        df, _ = load_csv(ROOT/"data/headlines.csv")
        self.assertEqual(set(model_rows(df.head(1))[0]), {"headline_id","headline","snippet"})
