import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('movie_graph', Path(__file__).resolve().parents[1] / 'tools' / 'build_movie_graph.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class MovieGraphTests(unittest.TestCase):
    def test_literal_links_and_missing_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, scripts = root / 'source', root / 'scripts'
            source.mkdir()
            (source / 'scene.DIR').write_bytes(b'data')
            script = scripts / 'INTRO' / 'INTRO' / 'casts' / 'Internal' / 'ScoreScript 1.ls'
            script.parent.mkdir(parents=True)
            script.write_text('  go(1, "scene.dir")\n  go(1, "missing.dir")\n  go(variable)\n', encoding='utf-8')
            data = module.collect(scripts, source)
            self.assertEqual(data['script_files'], 1)
            self.assertEqual(len(data['edges']), 2)
            edges = {x['target_basename']: x for x in data['edges']}
            self.assertEqual(edges['scene.dir']['resolution'], 'matched')
            self.assertEqual(edges['missing.dir']['resolution'], 'unmatched')
            self.assertEqual(edges['scene.dir']['origin_movie'], 'INTRO')


if __name__ == '__main__':
    unittest.main()
