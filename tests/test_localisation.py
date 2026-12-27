"""Keep custom-integration translation resources complete without a HA runtime."""

import json
from pathlib import Path
from string import Formatter
import unittest

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components/advatek_pixlite"


def leaves(value, path=()):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from leaves(item, (*path, key))
    else:
        yield path, value


class LocalisationTest(unittest.TestCase):
    def test_english_source_matches_installed_catalogue(self):
        self.assertEqual(
            json.loads((COMPONENT / "strings.json").read_text(encoding="utf-8")),
            json.loads((COMPONENT / "translations/en.json").read_text(encoding="utf-8")),
        )

    def test_arabic_keys_and_placeholders_match_english(self):
        english = dict(leaves(json.loads((COMPONENT / "translations/en.json").read_text(encoding="utf-8"))))
        arabic = dict(leaves(json.loads((COMPONENT / "translations/ar.json").read_text(encoding="utf-8"))))
        self.assertEqual(english.keys(), arabic.keys())
        for key, value in english.items():
            with self.subTest(key=key):
                self.assertIsInstance(arabic[key], str)
                self.assertTrue(arabic[key].strip())
                placeholders = lambda text: sorted(field for _, field, _, _ in Formatter().parse(text) if field is not None)
                self.assertEqual(placeholders(value), placeholders(arabic[key]))
                self.assertNotIn("[%key:", arabic[key])
                if key != ("title",):
                    self.assertTrue(any("\u0600" <= char <= "\u06ff" for char in arabic[key]))

    def test_user_option_values_and_dynamic_entity_placeholder_stay_stable(self):
        for locale in ("en", "ar"):
            catalogue = json.loads((COMPONENT / f"translations/{locale}.json").read_text(encoding="utf-8"))
            self.assertEqual(set(catalogue["selector"]["user_type"]["options"]), {"admin", "oper"})
            self.assertIn("{channel}", catalogue["entity"]["number"]["aux_intensity"]["name"])
