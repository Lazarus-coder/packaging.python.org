import unittest

from scripts.find_spec import find_specs


class SpecLookupTest(unittest.TestCase):
    index = {
        "docnames": ["guides/example", "specifications/pylock-toml"],
        "filenames": ["guides/example.rst", "specifications/pylock-toml.rst"],
        "titles": ["A guide", "pylock.toml Specification"],
        "alltitles": {
            "pylock.toml Specification": [[1, None]],
            "requires-python": [[0, "other"], [1, "requires-python"]],
        },
    }

    def test_heading_and_page_title(self):
        matches = list(find_specs(self.index, "PyLock requires python"))
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["source"], "source/specifications/pylock-toml.rst")
        self.assertEqual(
            matches[0]["href"], "build/specifications/pylock-toml.html#requires-python"
        )
        self.assertEqual(len(list(find_specs(self.index, "requires-python"))), 1)

    def test_page_matches_once_and_no_match_is_empty(self):
        matches = list(find_specs(self.index, "pylock.toml"))
        self.assertEqual(len(matches), 1)
        self.assertNotIn("#", matches[0]["href"])
        self.assertEqual(list(find_specs(self.index, "unknown")), [])
        with self.assertRaises(ValueError):
            list(find_specs(self.index, "..."))
