import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_offline_pages(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"), default_timeout=30).run()
        self.assertFalse(app.exception, str(app.exception))
        app.radio[0].set_value("Dashboard").run()
        self.assertFalse(app.exception, str(app.exception))
        self.assertEqual(app.metric[0].value,"133")
        app.text_input[0].set_value("cricket").run()
        self.assertFalse(app.exception)
        self.assertGreater(int(app.metric[0].value), 0)
        self.assertLess(int(app.metric[0].value), 133)
        app.radio[0].set_value("Daily Brief").run()
        app.button[0].click().run()
        self.assertFalse(app.exception, str(app.exception))
        self.assertTrue(len(app.expander)>0)
        app.radio[0].set_value("Headline Details").run()
        self.assertFalse(app.exception, str(app.exception))
