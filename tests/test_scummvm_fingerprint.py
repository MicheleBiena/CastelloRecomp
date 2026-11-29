import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('scummvm_fingerprint', Path(__file__).resolve().parents[1] / 'tools' / 'scummvm_fingerprint.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class FingerprintTests(unittest.TestCase):
    def test_short_and_long_files_use_exact_tail(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'fixture.bin'
            for data in (b'ab', b'prefix' + b'x' * 5000):
                p.write_bytes(data)
                info = module.fingerprint(p)
                self.assertEqual(info['size'], len(data))
                self.assertEqual(info['sha256'], hashlib.sha256(data).hexdigest())
                self.assertEqual(info['tail_bytes'], min(len(data), 5000))
                self.assertEqual(info['tail_md5'], hashlib.md5(data[-5000:]).hexdigest())

    def test_rejects_invalid_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'fixture.bin'
            p.write_bytes(b'x')
            with self.assertRaises(ValueError):
                module.fingerprint(p, 0)


if __name__ == '__main__':
    unittest.main()
