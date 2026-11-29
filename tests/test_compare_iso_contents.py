import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('compare_iso_contents', Path(__file__).resolve().parents[1] / 'tools' / 'compare_iso_contents.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ListingTests(unittest.TestCase):
    def test_listing_preserves_spaces_and_skips_directories(self):
        text = ('drwx------ 2 0 0 2048 ott 08 2023 CASTELLO\n'
                '-r-------- 1 0 0 23204 ott 18 2021 Castelo Mac\n'
                '-r-------- 1 0 0 12 nov 29 12:30 CASTELLO/FOO.AIF\n')
        self.assertEqual(module.parse_listing(text), [('Castelo Mac', 23204), ('CASTELLO/FOO.AIF', 12)])

    def test_rejects_parent_escape_and_nonregular_entries(self):
        with self.assertRaises(ValueError):
            module.parse_listing('-r-------- 1 0 0 12 nov 29 2021 ../file\n')
        with self.assertRaises(ValueError):
            module.parse_listing('lrwx------ 1 0 0 12 nov 29 2021 shortcut\n')


if __name__ == '__main__':
    unittest.main()
