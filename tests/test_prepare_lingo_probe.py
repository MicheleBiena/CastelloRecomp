import hashlib
import importlib.util
import struct
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('prepare_lingo_probe', Path(__file__).resolve().parents[1] / 'tools' / 'prepare_lingo_probe.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    # Synthetic container and synthetic handler; no game data required.
    blob = bytearray(400)
    blob[:4] = b'XFIR'
    blob[44:48] = b'pamm'
    struct.pack_into('<IHHII', blob, 48, 44, 24, 20, 1, 1)
    blob[76:80] = b'rcsL'
    struct.pack_into('<II', blob, 80, 218, 128)
    blob[128:132] = b'rcsL'
    struct.pack_into('<I', blob, 132, 218)
    start = 136
    struct.pack_into('>I', blob, start + 44, 65536 + 182)
    struct.pack_into('>H', blob, start + 72, 1)
    struct.pack_into('>I', blob, start + 74, 112)
    struct.pack_into('>II', blob, start + 116, 17, 92)
    code = bytearray(range(17))
    code[6] = 0x45
    blob[start + 92:start + 109] = code
    literal = b'c:\\castle\\cd\\scena2\\gatto.aif'
    blob[start + 160:start + 160 + len(literal)] = literal
    blob = bytes(blob)
    settings = {'sha256': hashlib.sha256(blob).hexdigest(), 'ids': {182: 'gatto.aif'},
                'code_sha256': hashlib.sha256(code).hexdigest()}
    return blob, settings


class LingoProbeTests(unittest.TestCase):
    def test_only_two_validated_bytes_change(self):
        source, settings = fixture()
        patched, changes = module.plan_movie(source, settings)
        row = changes[0]
        diff = [i for i, (a, b) in enumerate(zip(source, patched)) if a != b]
        self.assertEqual(diff, sorted([row['length_offset'] + 3, row['return_offset']]))
        self.assertEqual(patched[row['return_offset']], 1)
        self.assertEqual(struct.unpack_from('>I', patched, row['length_offset'])[0], 7)
        self.assertEqual(len(patched), len(source))

    def test_rejects_wrong_hash_or_handler(self):
        source, settings = fixture()
        with self.assertRaises(ValueError):
            module.plan_movie(source + b'wrong', settings)
        settings['code_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            module.plan_movie(source, settings)


if __name__ == '__main__':
    unittest.main()
