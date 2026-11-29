#!/usr/bin/env python3
"""Headless ScummVM smoke test. GAME MUST BE A DISPOSABLE COPY, not original media."""
import argparse, os, subprocess
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument('--scummvm', type=Path, required=True)
p.add_argument('--game-copy', type=Path, required=True)
p.add_argument('--work', type=Path, required=True)
p.add_argument('--seconds', type=int, default=12)
p.add_argument('--video', choices=('dummy', 'windows'), default='dummy')
p.add_argument('--graphics-mode', choices=('opengl', 'surfacesdl'), default='surfacesdl')
p.add_argument('--capture-frames', action='store_true', help='write proprietary PNG frames under work/dumps')
p.add_argument('--debugflags', default='', help='comma-separated Director debug channels; logs can become large')
p.add_argument('--start-movie', help='start directly at a Director movie; bypasses normal game startup')
a = p.parse_args()
game, work = a.game_copy.resolve(), a.work.resolve()
if not game.is_dir() or game == work or work in game.parents or game in work.parents:
    raise SystemExit('Provide a separate, disposable game copy outside the log directory')
work.mkdir(parents=True, exist_ok=True)
(work / 'saves').mkdir(exist_ok=True)
config = work / 'scummvm.ini'
if not config.exists():
    config.write_text('[scummvm]\nlast_window_width=640\nlast_window_height=480\n', encoding='utf-8')
env = os.environ.copy()
env['SDL_AUDIODRIVER'] = 'dummy'
if a.video == 'dummy':
    env['SDL_VIDEODRIVER'] = 'dummy'
else:
    env.pop('SDL_VIDEODRIVER', None)
startup = None
if os.name == 'nt' and a.video == 'windows':
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = subprocess.SW_HIDE
base = [str(a.scummvm.resolve()), '--config=' + str(work / 'scummvm.ini'),
        '--path=' + str(game), '--savepath=' + str(work / 'saves')]
run_flags = ['--gfx-mode=' + a.graphics_mode, '--debuglevel=' + ('5' if a.debugflags else '3'), '--no-fullscreen']
flags = [x for x in a.debugflags.split(',') if x]
if a.capture_frames and 'screenshot' not in flags:
    flags.append('screenshot')
if flags:
    run_flags.append('--debugflags=' + ','.join(flags))
if a.start_movie:
    run_flags.append('--start-movie=' + a.start_movie)
run_flags.append('director:director')
success = {}
for name, extra, timeout in (
    ('detect', ['--detect'], 30),
    ('run', run_flags, a.seconds),
):
    try:
        r = subprocess.run(base + extra, capture_output=True, env=env, timeout=timeout, startupinfo=startup, cwd=str(work))
        output, status = r.stdout + b'\n' + r.stderr, str(r.returncode)
    except subprocess.TimeoutExpired as e:
        output, status = (e.stdout or b'') + b'\n' + (e.stderr or b''), 'timeout'
    (work / (name + '.log')).write_bytes(output)
    if a.start_movie:
        movie_name = a.start_movie.split('@', 1)[0].replace('\\', '/').rsplit('/', 1)[-1].encode('utf-8').lower()
        run_ok = b'loading initial movie' in output.lower() and movie_name in output.lower()
    else:
        run_ok = b"Loading movie 'SCELTA.DIR'" in output
    success[name] = (b'director:director' in output if name == 'detect' else run_ok)
    print(name, 'status:', status, 'expected marker:', success[name], 'log:', work / (name + '.log'))
if not all(success.values()):
    raise SystemExit(1)
