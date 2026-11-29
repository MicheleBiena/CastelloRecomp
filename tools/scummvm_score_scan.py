#!/usr/bin/env python3
"""Inspect sprite bounds for specified scripts at selected Director frames.

A direct frame start bypasses normal game state and is not a gameplay test.
All diagnostic output may contain proprietary game information; keep it local.
"""
import argparse
import concurrent.futures
import json
import os
import re
import subprocess
from pathlib import Path

SPRITE = re.compile(r'Score::updateSprites\(\): CH:\s*(\d+).*?\[bbox: (-?\d+),(-?\d+),(-?\d+),(-?\d+)\].*?\[script: member (\d+) of castLib (\d+)\]')


def parse_sprites(text, wanted):
    unique = set()
    for line in text.splitlines():
        match = SPRITE.search(line)
        if not match:
            continue
        channel, left, top, right, bottom, member, cast = map(int, match.groups())
        if member in wanted:
            unique.add((member, cast, channel, left, top, right, bottom))
    return [{'script': x[0], 'cast_lib': x[1], 'channel': x[2], 'bbox': list(x[3:])}
            for x in sorted(unique)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scummvm', type=Path, required=True)
    p.add_argument('--game-copy', type=Path, required=True)
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--movie', required=True)
    p.add_argument('--frames', type=int, nargs='+', required=True)
    p.add_argument('--script-ids', type=int, nargs='+', required=True)
    p.add_argument('--workers', type=int, default=2, choices=range(1, 5))
    a = p.parse_args()
    exe, game, work = a.scummvm.resolve(), a.game_copy.resolve(), a.work.resolve()
    if not exe.is_file() or not game.is_dir() or game == work or game in work.parents or work in game.parents:
        p.error('provide executable and separate game copy/work directories')
    if any(x < 1 for x in a.frames) or len(a.frames) != len(set(a.frames)):
        p.error('frame numbers must be positive and unique')
    if work.exists() and any(work.iterdir()):
        p.error('work directory must be empty for a reproducible scan')
    work.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.pop('SDL_VIDEODRIVER', None)
    env['SDL_AUDIODRIVER'] = 'dummy'

    def run(frame):
        out = work / str(frame)
        out.mkdir()
        config = out / 'scummvm.ini'
        config.write_text('[scummvm]\nlast_window_width=640\nlast_window_height=480\n', encoding='ascii')
        si = None
        if os.name == 'nt':
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = subprocess.SW_HIDE
        command = [str(exe), '--config=' + str(config), '--path=' + str(game), '--savepath=' + str(out),
                   '--gfx-mode=opengl', '--debuglevel=5', '--debugflags=images,fewframesonly,fast',
                   '--no-fullscreen', '--start-movie=' + a.movie + '@' + str(frame), 'director:director']
        try:
            r = subprocess.run(command, cwd=out, env=env, startupinfo=si, capture_output=True, timeout=15)
            data, status = r.stdout + b'\n' + r.stderr, r.returncode
        except subprocess.TimeoutExpired as e:
            data, status = (e.stdout or b'') + b'\n' + (e.stderr or b''), None
        (out / 'run.log').write_bytes(data)
        text = data.decode('utf-8', errors='replace')
        return {'frame_requested': frame, 'exit': status, 'sprites': parse_sprites(text, set(a.script_ids))}

    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        results = list(pool.map(run, a.frames))
    (work / 'results.json').write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    print('Frames:', len(results), 'with matching sprites:', sum(bool(x['sprites']) for x in results),
          'failed or timed out:', sum(x['exit'] != 0 for x in results))
    if any(x['exit'] != 0 for x in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
