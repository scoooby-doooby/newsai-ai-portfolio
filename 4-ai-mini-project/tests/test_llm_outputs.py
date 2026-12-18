import unittest
from core.data_loader import load_csv
from core.config import ROOT
from core.categorizer import categorize
from core.clickbait import detect_clickbait
from core.brief import generate_brief
from core.validators import ValidationError
from core.analytics import combine, summarize, filter_rows
from core.demo import demo_labels, demo_brief


class FakeClient:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.calls = 0

    def request(self, prompt, rows, model):
        self.calls += 1
        return next(self.outputs)


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.df,_ = load_csv(ROOT/"data/headlines.csv")
        self.one = self.df.head(1)
        self.ident = self.one.iloc[0].headline_id

    def test_retry_category(self):
        good = {"results":[{"headline_id":self.ident,"category":"Politics"}]}
        client = FakeClient([{"results":[]},good])
        actual = categorize(self.one,client,"mock","test")
        self.assertEqual(actual[0]["category"],"Politics")
        self.assertEqual(client.calls,2)

    def test_category_fallback(self):
        client = FakeClient([None,None])
        self.assertEqual(categorize(self.one,client,"mock","test")[0]["category"],"Other")

    def test_clickbait_unknown(self):
        client = FakeClient([None,None])
        self.assertIsNone(detect_clickbait(self.one,client,"mock","test")[0]["is_clickbait"])

    def test_brief_retry(self):
        good = {"sentences":[{"sentence":"The council scheduled a meeting.","headline_ids":[self.ident]}]}
        client = FakeClient([{"sentences":[]},good])
        self.assertEqual(len(generate_brief(self.one,client,"mock","test")),1)
        self.assertEqual(client.calls,2)

    def test_brief_failure(self):
        with self.assertRaises(ValidationError):
            generate_brief(self.one,FakeClient([None,None]),"mock","test")

    def test_offline_results(self):
        a,b = demo_labels(self.df)
        results = combine(self.df,a,b)
        self.assertEqual(summarize(results)["total"],133)
        self.assertEqual(summarize(results)["categories"],7)
        self.assertEqual(summarize(results)["clickbait"],3)
        brief = demo_brief(results[results.date=="2026-12-17"])
        self.assertTrue(brief)

    def test_satire_and_filter(self):
        d,_ = load_csv(ROOT/"tests/edge_cases.csv")
        a,b = demo_labels(d)
        result = combine(d,a,b)
        self.assertFalse(bool(result.iloc[0].is_clickbait))
        self.assertEqual(len(filter_rows(result,["Sports"],"All dates","All sources","cricket","Flagged")),1)

    def test_regression_software_startup(self):
        row = self.df[self.df.headline.str.contains("Software startup")].head(1)
        cats,_ = demo_labels(row)
        self.assertEqual(cats[0]["category"],"Technology")
