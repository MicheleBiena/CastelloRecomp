import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
spec = importlib.util.spec_from_file_location('verify_lingo_probe', TOOLS / 'verify_lingo_probe.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class VerifyProbeTests(unittest.TestCase):
    def test_detects_changed_missing_and_extra_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, candidate = Path(tmp) / 'source', Path(tmp) / 'candidate'
            source.mkdir()
            candidate.mkdir()
            (source / 'same.bin').write_bytes(b'same')
            (candidate / 'same.bin').write_bytes(b'same')
            (source / 'changed.bin').write_bytes(b'old')
            (candidate / 'changed.bin').write_bytes(b'new')
            (source / 'missing.bin').write_bytes(b'missing')
            (candidate / 'extra.bin').write_bytes(b'extra')
            with patch.object(module, 'FILES', {}):
                result = module.verify(source, candidate)
            self.assertEqual(result['incorrect'], ['changed.bin'])
            self.assertEqual(result['missing'], ['missing.bin'])
            self.assertEqual(result['extra'], ['extra.bin'])


if __name__ == '__main__':
    unittest.main()
