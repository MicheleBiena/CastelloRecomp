import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('score_scan', Path(__file__).resolve().parents[1] / 'tools' / 'scummvm_score_scan.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ScoreScanTests(unittest.TestCase):
    def test_extracts_bounds_and_deduplicates(self):
        line = 'Score::updateSprites(): CH: 25 castId: member 21 of castLib 1 invalid: 0 [ink: 36] [bbox: 42,264,95,295] [type: 1] [script: member 183 of castLib 1]'
        result = module.parse_sprites(line + '\n' + line, {183})
        self.assertEqual(result, [{'script': 183, 'cast_lib': 1, 'channel': 25, 'bbox': [42, 264, 95, 295]}])
        self.assertEqual(module.parse_sprites(line, {184}), [])


if __name__ == '__main__':
    unittest.main()
