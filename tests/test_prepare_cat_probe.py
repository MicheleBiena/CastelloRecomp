import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('prepare_cat_probe', Path(__file__).resolve().parents[1] / 'tools' / 'prepare_cat_probe.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PrepareCatProbeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.source, self.workspace = root / 'source', root / 'workspace'
        self.workspace.mkdir()
        for lang in ('ENG', 'ITA'):
            parent = self.source / 'CASTELLO' / 'SUONI' / lang / 'SCENA2'
            parent.mkdir(parents=True)
            (parent / 'GATTO.AIF').write_bytes(b'original audio')

    def test_prepare_preserves_source_and_rejects_overwrite(self):
        target = self.workspace / 'game'
        result = module.prepare(self.source, self.workspace, target)
        self.assertEqual(result['alias'], 'SCENA2/GATTO.AIF')
        self.assertEqual((target / result['alias']).read_bytes(), b'original audio')
        self.assertFalse((self.source / result['alias']).exists())
        with self.assertRaises(FileExistsError):
            module.prepare(self.source, self.workspace, target)

    def test_mismatched_language_files_are_rejected_before_copy(self):
        (self.source / 'CASTELLO' / 'SUONI' / 'ITA' / 'SCENA2' / 'GATTO.AIF').write_bytes(b'different')
        target = self.workspace / 'game'
        with self.assertRaises(ValueError):
            module.prepare(self.source, self.workspace, target)
        self.assertFalse(target.exists())


if __name__ == '__main__':
    unittest.main()
