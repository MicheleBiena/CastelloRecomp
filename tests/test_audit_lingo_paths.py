import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('audit_lingo_paths', Path(__file__).resolve().parents[1] / 'tools' / 'audit_lingo_paths.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AuditTests(unittest.TestCase):
    def test_absolute_paths_grouping_and_directory_matching(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts, source = root / 'scripts', root / 'source'
            scripts.mkdir()
            (scripts / 'a.ls').write_text('play "C:\\legacy\\scene\\sound.aif"\nplay "c:\\legacy\\scene\\SOUND.AIF"\n', encoding='utf-8')
            (scripts / 'b.ls').write_text('play "relative/sound.aif"\n', encoding='utf-8')
            for language, data in [('eng', b'a'), ('ita', b'b')]:
                parent = source / language / 'SCENE'
                parent.mkdir(parents=True)
                (parent / 'sound.aif').write_bytes(data)
            wrong = source / 'eng' / 'other'
            wrong.mkdir()
            (wrong / 'sound.aif').write_bytes(b'c')
            result = module.audit(scripts, source)
            self.assertEqual(result['script_files'], 2)
            self.assertEqual(len(result['absolute_audio_paths']), 1)
            row = result['absolute_audio_paths'][0]
            self.assertEqual(len(row['occurrences']), 2)
            self.assertEqual(len(row['source_candidates']), 2)
            self.assertFalse(row['all_candidates_identical'])


if __name__ == '__main__':
    unittest.main()
