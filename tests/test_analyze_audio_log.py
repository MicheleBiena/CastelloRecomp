import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('analyze_audio_log', Path(__file__).resolve().parents[1] / 'tools' / 'analyze_audio_log.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AudioLogTests(unittest.TestCase):
    def test_counts_calls_resolutions_and_failures(self):
        lines = [
            '[time] call:suona(2, 255, "GATTO.AIF")',
            '[time] call:suona(2, 255, "gatto.aif")',
            '[time] findAbsolutePath(): resolved "C:\\x\\gatto.aif" -> "CASTELLO/SUONI/ITA/SCENA2/GATTO.AIF"',
            '[time] WARNING: Failed to open c:\\old\\cat.aif!',
            '[time] findPath(): resolved "hello.dir" -> "HELLO.DIR"',
        ]
        result = module.summarize(lines)
        self.assertEqual(result['suona_calls_by_filename'], {'gatto.aif': 2})
        self.assertEqual(len(result['resolved_audio']), 1)
        self.assertEqual(result['resolved_audio'][0]['count'], 1)
        self.assertEqual(result['failed_audio'][0]['requested'], 'c:\\old\\cat.aif')


if __name__ == '__main__':
    unittest.main()
