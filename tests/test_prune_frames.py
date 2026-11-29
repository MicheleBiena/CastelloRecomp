import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('prune_frames', Path(__file__).resolve().parents[1] / 'tools' / 'prune_frames.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PruneFramesTests(unittest.TestCase):
    def test_keeps_first_last_pinned_and_non_dump_screenshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dumps = root / 'capture' / 'dumps'
            dumps.mkdir(parents=True)
            prefix = 'CASTELLO-SCENA2A.DIR-MovieScript-'
            for n in (1, 2, 100, 101):
                (dumps / (prefix + str(n) + '.png')).write_bytes(b'x')
            other = root / 'screenshots'
            other.mkdir()
            (other / (prefix + '2.png')).write_bytes(b'x')
            result = module.candidates(root)
            self.assertEqual([p.name for p in result], [prefix + '2.png'])


if __name__ == '__main__':
    unittest.main()
