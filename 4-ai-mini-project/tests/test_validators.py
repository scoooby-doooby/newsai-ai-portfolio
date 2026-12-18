import unittest
from core.validators import check_results, check_brief, ValidationError


class ValidationTests(unittest.TestCase):
    def test_valid_category(self):
        self.assertEqual(check_results({"results":[{"headline_id":"H1","category":"Sports"}]}, ["H1"], "category")[0]["category"], "Sports")

    def test_invalid_category(self):
        with self.assertRaises(ValidationError):
            check_results({"results":[{"headline_id":"H1","category":"Invented"}]}, ["H1"], "category")

    def test_unknown_id(self):
        with self.assertRaises(ValidationError):
            check_results({"results":[{"headline_id":"H9","category":"Sports"}]}, ["H1"], "category")

    def test_missing_id(self):
        with self.assertRaises(ValidationError):
            check_results({"results":[]}, ["H1"], "category")

    def test_duplicate_id(self):
        row = {"headline_id":"H1","category":"Sports"}
        with self.assertRaises(ValidationError):
            check_results({"results":[row,row]}, ["H1"], "category")

    def test_string_boolean(self):
        with self.assertRaises(ValidationError):
            check_results({"results":[{"headline_id":"H1","is_clickbait":"false","reason":"Plain wording"}]}, ["H1"], "clickbait")

    def test_valid_clickbait(self):
        result = check_results({"results":[{"headline_id":"H1","is_clickbait":False,"reason":"Plain wording"}]}, ["H1"], "clickbait")
        self.assertIs(result[0]["is_clickbait"],False)

    def test_valid_brief(self):
        result = check_brief({"sentences":[{"sentence":"The library opened a reading room.","headline_ids":["H1"]}]},{"H1"})
        self.assertEqual(len(result),1)

    def test_brief_missing_citation(self):
        with self.assertRaises(ValidationError):
            check_brief({"sentences":[{"sentence":"A headline.","headline_ids":[]}]},{"H1"})

    def test_brief_invented_citation(self):
        with self.assertRaises(ValidationError):
            check_brief({"sentences":[{"sentence":"A headline.","headline_ids":["H2"]}]},{"H1"})

    def test_brief_word_limit(self):
        with self.assertRaises(ValidationError):
            check_brief({"sentences":[{"sentence":"word "*201,"headline_ids":["H1"]}]},{"H1"})

    def test_brief_opinion(self):
        with self.assertRaises(ValidationError):
            check_brief({"sentences":[{"sentence":"An amazing event.","headline_ids":["H1"]}]},{"H1"})
