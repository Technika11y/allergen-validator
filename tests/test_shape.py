"""2026-11-30 re-audit: a string where a list belongs made the safety check fail OPEN."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from allergen.validate import validate

ENV = dict(os.environ, PYTHONPATH=os.path.join(os.path.dirname(__file__), "..", "src"))


class ShapeFailsClosed(unittest.TestCase):
    def test_string_ingredients_is_refused_not_passed(self):
        with self.assertRaises(ValueError):
            validate({"ingredients": "peanut", "declared_allergens": []})

    def test_every_list_field_is_checked(self):
        for key in ("ingredients", "declared_allergens", "facility_allergens", "may_contain"):
            for bad in ("peanut", [1, 2], [None], {"a": 1}):
                with self.subTest(key=key, bad=bad):
                    with self.assertRaises(ValueError):
                        validate({"ingredients": ["peanut"], key: bad})

    def test_unknown_regime_is_refused(self):
        with self.assertRaises(ValueError):
            validate({"ingredients": ["peanut"], "regime": "UK"})

    def test_list_form_still_catches_the_peanut(self):
        f = validate({"ingredients": ["peanut"], "declared_allergens": []})
        self.assertIn("undeclared-allergen", [x["rule"] for x in f])

    def test_cli_exits_2_on_string_ingredients(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"ingredients": "peanut", "declared_allergens": []}, fh)
        try:
            r = subprocess.run([sys.executable, "-m", "allergen.cli", fh.name], capture_output=True, text=True, env=ENV)
        finally:
            os.unlink(fh.name)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
