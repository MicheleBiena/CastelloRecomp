#!/usr/bin/env python3
"""Create an isolated, hash-gated experiment that removes eight duplicate audio calls.

This is a research probe for one identified edition, not a general-purpose patcher.
It modifies only a newly created game copy and preserves original media.
"""
import argparse
import hashlib
import json
import shutil
import struct
from pathlib import Path

FILES = {
    'SCENA2A.DIR': {
        'sha256': '953d9e91b6de5701efad518db59e010cd2fcb15c28b9ebe579814093065db5f2',
        'ids': {176: 'doremifa.aif', 182: 'gatto.aif', 183: 'api1.aif',
                192: 'maiale.aif', 260: 'doremifa.aif', 261: 'gatto.aif'},
        'code_sha256': 'bf628af67589dc09b3c8cf107c6465646f53b3fab0151e1e515a348fdf21b545',
    },
    'SCENA2B.DIR': {
        'sha256': 'c9f1bd6761d8e0e225cf9ecf5890da9cf0991f8db5520b7db4dcc1a434643eb8',
        'ids': {166: 'porta2b.aif'},
        'code_sha256': '553a6efab07c3d51e118b0fc07e0212268114300d20a0c5d0b26551318f10efe',
    },
    'SC2BDA5.DIR': {
        'sha256': '9e8703c1672d5156429f0e42bcc13c1781407c3cad6a7d7b10d171b26a1e383c',
        'ids': {166: 'porta2b.aif'},
        'code_sha256': '553a6efab07c3d51e118b0fc07e0212268114300d20a0c5d0b26551318f10efe',
    },
}


def plan_movie(blob, spec):
    """Return a patched copy and offsets; all bytes and boundaries are validated."""
    if hashlib.sha256(blob).hexdigest() != spec['sha256']:
        raise ValueError('source movie SHA-256 differs from known edition')
    if blob[:4] == b'RIFX':
        endian, mmap_tag = '>', b'mmap'
    elif blob[:4] == b'XFIR':
        endian, mmap_tag = '<', b'pamm'
    else:
        raise ValueError('unsupported container')
    if len(blob) < 76 or blob[44:48] != mmap_tag:
        raise ValueError('unexpected mmap header')
    map_len = struct.unpack_from(endian + 'I', blob, 48)[0]
    head, entry, capacity, used = struct.unpack_from(endian + 'HHII', blob, 52)
    if head < 24 or entry < 20 or used > capacity or head + entry * capacity > map_len or 52 + map_len > len(blob):
        raise ValueError('invalid mmap bounds')
    result = bytearray(blob)
    found = {}
    for i in range(used):
        pos = 52 + head + entry * i
        raw_tag = blob[pos:pos + 4]
        tag = raw_tag if endian == '>' else raw_tag[::-1]
        if tag != b'Lscr':
            continue
        size, offset = struct.unpack_from(endian + 'II', blob, pos + 4)
        if offset + 8 + size > len(blob) or blob[offset:offset + 4] != raw_tag:
            raise ValueError('invalid chunk bounds or tag')
        if size < 92:
            continue
        data_start = offset + 8
        data = blob[data_start:data_start + size]
        cast_id = struct.unpack_from('>I', data, 44)[0]
        member = cast_id & 0xffff
        if cast_id >> 16 != 1 or member not in spec['ids']:
            continue
        if member in found:
            raise ValueError('duplicate target cast member')
        count = struct.unpack_from('>H', data, 72)[0]
        record = struct.unpack_from('>I', data, 74)[0]
        if count != 1 or record + 12 > len(data):
            raise ValueError('unexpected handler table')
        code_len, code_off = struct.unpack_from('>II', data, record + 4)
        if code_off + code_len > len(data) or code_len != 17:
            raise ValueError('invalid handler bytecode bounds')
        if hashlib.sha256(data[code_off:code_off + code_len]).hexdigest() != spec['code_sha256'] or data[code_off + 6] != 0x45:
            raise ValueError('handler bytecode does not match expected instructions')
        literal = ('c:\\castle\\cd\\scena2\\' + spec['ids'][member]).encode('ascii')
        if literal.lower() not in data.lower():
            raise ValueError('expected path literal absent')
        # Preserve the existing go() and terminate its handler immediately after it.
        # Length is in the Lscr handler record; instructions remain in the local copy
        # but are no longer part of the executable handler.
        length_at = data_start + record + 4
        return_at = data_start + code_off + 6
        struct.pack_into('>I', result, length_at, 7)
        result[return_at] = 0x01
        found[member] = {'cast_member': member, 'chunk_index': i,
                         'length_offset': length_at, 'return_offset': return_at,
                         'audio_basename': spec['ids'][member]}
    if set(found) != set(spec['ids']):
        raise ValueError('missing target cast members: ' + repr(sorted(set(spec['ids']) - set(found))))
    return bytes(result), [found[k] for k in sorted(found)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    a = parser.parse_args()
    source, workspace, target, manifest = map(Path.resolve, (a.source, a.workspace, a.target, a.manifest))
    if not source.is_dir() or not workspace.is_dir():
        parser.error('source and workspace must exist')
    if workspace not in target.parents or source == target or source in target.parents or target in source.parents:
        parser.error('target must be a separate directory inside workspace')
    if workspace not in manifest.parents or target in manifest.parents or manifest.exists() or target.exists():
        parser.error('target and manifest must be new; manifest must be outside target and inside workspace')
    plans = {}
    for name, spec in FILES.items():
        source_file = source / 'CASTELLO' / name
        data, changes = plan_movie(source_file.read_bytes(), spec)
        plans[name] = (data, changes)
    # Validate every target before making the isolated copy.
    shutil.copytree(source, target)
    report = []
    for name, (data, changes) in plans.items():
        output = target / 'CASTELLO' / name
        if hashlib.sha256(output.read_bytes()).hexdigest() != FILES[name]['sha256']:
            raise RuntimeError('copied source changed during preparation')
        output.write_bytes(data)
        report.append({'movie': name, 'source_sha256': FILES[name]['sha256'],
                       'patched_sha256': hashlib.sha256(data).hexdigest(), 'changes': changes})
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps({'experiment': 'duplicate audio handler probe', 'movies': report}, indent=2) + '\n', encoding='utf-8')
    print('Prepared experimental copy:', target, 'patched handlers:', sum(len(x['changes']) for x in report))


if __name__ == '__main__':
    main()
