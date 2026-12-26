#!/usr/bin/env python3
"""What If Toon Kit. Needs FFmpeg, and Blender 5 or a Chrome / Edge browser (one of the two is enough).
    python3 kit/make.py check                     what is installed, and which way you can work
    python3 kit/make.py new "My video title"      a new folder in videos/ with a script and scenes to change
                                                  --from=campfire copies another example, --tall makes it 1080x1920 for phones
    python3 kit/make.py voice SLUG [--draft | --eleven [--yes]]
    python3 kit/make.py preview SLUG [1.5,2,3.2]  one sheet of pictures, fast: always look at it before you render
    python3 kit/make.py render SLUG [--fast]      videos/SLUG/out/final.mp4 (stop and start again whenever you like)
    python3 kit/make.py look SLUG                 after the render: one sheet of pictures from the film, and what a viewer would notice
    python3 kit/make.py take SLUG                 for the Claude chat: script.json and scene.js from Downloads -> videos/SLUG, then the preview (--paste: from the clipboard)
    python3 kit/make.py join NAME PART PART ...   finished videos -> one long film in films/ (--fade=0.4 for soft joins)
    python3 kit/make.py models                    every model in 3D, and the step-by-step guide, in your browser
    python3 kit/make.py pack                      free-chat/: the kit as files for the free Claude chat (and all of it in drop-into-claude.txt)
    python3 kit/make.py model FILE.py             run a model script in Blender, save the model, make its picture
    python3 kit/make.py index                     rewrite MODELS.md and models/index.json
    python3 kit/make.py scan                      look for keys and private data before you share the folder
  Blender way: videos/SLUG/scene.py               python3 kit/make.py open SLUG   shows the scene in Blender
  Browser way: videos/SLUG/scene.js               python3 kit/make.py web SLUG    shows the video with a play bar
    preview and render use the browser by themselves when there is no Blender or no scene.py. Else add --web."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; KIT = ROOT / 'kit'
sys.path.insert(0, str(KIT)); sys.dont_write_bytecode = True


EXAMPLES = ('robot-coffee', 'campfire', 'inside-volcano', 'paper-map')


def find_blender():
    if os.environ.get('BLENDER') == 'none': return None                       # pretend it is not there
    for p in (os.environ.get('BLENDER'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender', *sorted(map(str, Path('C:/Program Files/Blender Foundation').glob('*/blender.exe')), reverse=True)):
        if p and Path(p).exists(): return p


def blender():
    p = find_blender()
    if not p: raise SystemExit('This step needs Blender. Get it free at https://www.blender.org/download/ (or set the BLENDER variable to the program).')
    return p


def browser():
    P = [os.environ.get('BROWSER_APP'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Chromium.app/Contents/MacOS/Chromium', *map(shutil.which, ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'chrome', 'msedge')), *(f'{os.environ.get(v)}/{x}' for v in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if os.environ.get(v) for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe'))]
    return next((p for p in P if p and Path(p).exists()), None)


def use_web(slug, a):
    d = folder(slug); py, js = (d / 'scene.py').exists(), (d / 'scene.js').exists()
    if not py and not js: raise SystemExit(f'videos/{slug} has no scene.py and no scene.js.')
    return '--web' in a or not py or (js and not find_blender())


def bl(*a, **k): return subprocess.run([blender(), '-b', '--factory-startup', '--python-exit-code', '1', '-P', *map(str, a)], **k)


def quiet(*a):
    r = bl(*a, capture_output=True, text=True)
    if r.returncode: raise SystemExit('Blender stopped:\n' + '\n'.join([l for l in (r.stdout + r.stderr).splitlines() if l.strip() and not l.startswith(('Blender ', 'Read '))][-14:]))
    return r.stdout


def folder(slug):
    d = ROOT / 'videos' / slug
    if not (d / 'script.json').exists(): raise SystemExit(f'No video "{slug}". There are: ' + ', '.join(sorted(p.parent.name for p in ROOT.glob('videos/*/script.json'))))
    return d


def check(*_):
    def say(good, name, text): print(('  OK   ' if good else '  --   ') + f'{name:<12}{text}'); return good
    b = find_blender(); v = subprocess.run([b, '--version'], capture_output=True, text=True).stdout.split('\n')[0].replace('Blender ', '') if b else ''; good_b = bool(b) and int(re.search(r'\d+', v)[0]) >= 5
    f = shutil.which('ffmpeg') and shutil.which('ffprobe'); w = browser()
    say(bool(f), 'FFmpeg', subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout.split()[2] if f else 'missing, needed for both ways: https://ffmpeg.org/download.html')
    say(good_b, 'Blender', v if good_b else (f'{v} is too old, you need 5.0 or newer: ' if b else 'not found: ') + 'https://www.blender.org/download/'); say(bool(w), 'Browser', Path(w).stem if w else 'no Chrome or Edge found: https://www.google.com/chrome/')
    say(True, 'Models', f"{len(json.loads((ROOT / 'models/index.json').read_text()))} ready to use")
    import voice; say(bool(voice.api_key()), 'ElevenLabs', 'key found (not shown)' if voice.api_key() else 'no key. Optional: your own recordings work too')
    ok = bool(f) and (good_b or bool(w)); py = 'python' if os.name == 'nt' else 'python3'
    if ok:
        print('\nYou can work with ' + ' and '.join([x for x, y in (('Blender (scene.py)', good_b), ('the browser (scene.js, add --web)', w)) if y]) + f'.\nTry: {py} kit/make.py render robot-coffee --web')
        sys.exit(0)
    want = [x for x, y in (('ffmpeg', f), ('chrome', w or good_b)) if not y]; print('\nStill missing: ' + ' and '.join(want) + '.')
    if sys.platform == 'darwin':
        if not shutil.which('brew'): print('First install Homebrew: open https://brew.sh and paste its one line into Terminal.')
        print('Type this:  ' + ' && '.join({'ffmpeg': 'brew install ffmpeg', 'chrome': 'brew install --cask google-chrome'}[x] for x in want))
    elif os.name == 'nt': print('Type this:  winget install ' + ' '.join({'ffmpeg': 'Gyan.FFmpeg', 'chrome': 'Google.Chrome'}[x] for x in want) + '\nThen close this window and open a new one, so Windows finds it.')
    else: print('Type this:  sudo apt install ' + ' '.join({'ffmpeg': 'ffmpeg', 'chrome': 'chromium'}[x] for x in want))
    print(f'Then again:  {py} kit/make.py check'); sys.exit(1)


def slug_of(title): return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:50].strip('-') or 'my-video'


def new(*a):
    title = next((x for x in a if not x.startswith('--')), 'My video'); src = folder(next((x.split('=', 1)[1] for x in a if x.startswith('--from=')), 'robot-coffee')); slug = slug_of(title); d = ROOT / 'videos' / slug
    if d.exists(): raise SystemExit(f'videos/{slug} is already there.')
    (d / 'voice').mkdir(parents=True); ep = json.loads((src / 'script.json').read_text()); ep['title'] = title
    if '--tall' in a: ep['size'] = [1080, 1920]
    (d / 'script.json').write_text(json.dumps(ep, indent=2, ensure_ascii=False) + '\n'); names = [x for x in ('scene.py', 'scene.js') if (src / x).exists()]; [shutil.copy(src / x, d / x) for x in names]; [shutil.copy(x, d / x.name) for x in src.glob('*.js') if x.name != 'scene.js']
    about = {'scene.py': 'the pictures (Blender way)', 'scene.js': 'the pictures (browser way)'}
    print(f'videos/{slug}/   a copy of {src.name} to change\n  script.json   the lines, the length, the voice\n' + ''.join(f'  {x:<14}{about[x]}\n' for x in names) + '  voice/        your recordings go here\n' + ('You only need one of the two scene files.\n' if len(names) > 1 else '') + 'Now change the files, or ask your AI to do it.')


def take(slug, *a):
    """The Claude chat hands over two files. This puts them where they belong and shows the pictures: one command instead of five steps."""
    slug = slug_of(slug); d = ROOT / 'videos' / slug; box = Path(next((x.split('=', 1)[1] for x in a if x.startswith('--from=')), Path.home() / 'Downloads')).expanduser(); got = []
    if slug in EXAMPLES: raise SystemExit(f'{slug} is an example of the kit. Pick another name for your film.')
    for name in ('script.json', 'scene.js'):                                   # a browser calls the second download "scene (1).js"
        stem, end = name.split('.'); fit = [p for p in box.glob(f'{stem}*.{end}') if re.fullmatch(rf'{stem}[ _-]?(\(?\d+\)?)?\.{end}', p.name)]; p = max(fit, key=lambda p: p.stat().st_mtime, default=None)
        if p and (not (d / name).exists() or p.stat().st_mtime > (d / name).stat().st_mtime): got.append((p, name))
    if '--paste' in a:                                                         # the user clicked Copy on a code block: is it the script or the scene?
        cmd = ['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw'] if os.name == 'nt' else ['pbpaste'] if sys.platform == 'darwin' else ['xclip', '-o', '-selection', 'clipboard']
        t = re.sub(r'\A\s*```\w*\n|\n```\s*\Z', '', subprocess.run(cmd, capture_output=True, encoding='utf-8').stdout or ''); name = 'scene.js' if 'export default' in t else 'script.json' if '"lines"' in t else None
        if not name: raise SystemExit('The clipboard holds no script and no scene. Click Copy on one of the two blocks in the chat, then run this line again.')
        import tempfile; p = Path(tempfile.mkdtemp(prefix='toon-kit-')) / name; p.write_text(t, encoding='utf-8'); got = [(p, name)]
    if not got and not (d / 'scene.js').exists(): raise SystemExit(f'No script.json or scene.js in {box.name}. Download both files from the chat first, then run this line again.\nThe chat shows code instead of files? Click Copy on each block and run, once per block:  python3 kit/make.py take {slug} --paste')
    for p, name in got:
        body = p.read_text(encoding='utf-8')
        if name == 'script.json':
            try: ep = json.loads(body); assert ep['lines'] and ep['length'] and ep['size']
            except Exception as e: raise SystemExit(f'{p.name} is not a complete script ({type(e).__name__}: {e}). Paste this line into the chat and ask for the whole file again.')
        elif 'export default' not in body: raise SystemExit(f'{p.name} is not a complete scene: "export default" is missing. Ask the chat for the whole file again.')
    (d / 'voice').mkdir(parents=True, exist_ok=True)
    if (d / 'out').exists() and got: (d / 'out/before').mkdir(exist_ok=True); [shutil.copy2(d / n, d / 'out/before' / n) for _, n in got if (d / n).exists()]       # the last version, in case the new one is worse
    for p, name in got: shutil.copyfile(p, d / name); print(f'  {p.name} -> videos/{slug}/{name}')
    if not got: print('  Nothing newer in Downloads, so this shows the film as it is.')
    if not (d / 'script.json').exists() or not (d / 'scene.js').exists(): raise SystemExit('Good. Now copy the other block and run the same line again.' if '--paste' in a else 'One of the two files is still missing. The film needs script.json and scene.js.')
    real = [x for x in (d / 'voice').glob('*.*') if x.suffix.lower() in ('.wav', '.mp3', '.m4a', '.flac', '.ogg')]
    if any(n == 'script.json' for _, n in got) or not (d / 'voice/timing.json').exists(): voice_(slug, *([] if real else ['--draft']))
    preview(slug, '--web'); show_file(d / 'out/preview.jpg'); py = 'python' if os.name == 'nt' else 'python3'
    print(f'\nDrop that picture into the chat and say what you want to change.\nHappy with it?  {py} kit/make.py render {slug} --web')


def show_file(p):
    """Open a picture with the program the computer uses for it. Not when an AI or a test runs this."""
    if not sys.stdout.isatty(): return
    if os.name == 'nt': os.startfile(p)
    else: subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', str(p)], capture_output=True)


def voice_(slug, *a):
    import voice; folder(slug); voice.run(slug, '--draft' in a, '--eleven' in a, '--yes' in a)


def ready(slug):
    d = folder(slug)
    if not (d / 'voice/timing.json').exists(): voice_(slug)
    return d, json.loads((d / 'script.json').read_text())


def preview(slug, *a):
    times = next((x for x in a if not x.startswith('--')), None); d, ep = ready(slug); n = min(24, max(8, round(ep['length']))); t = times or ','.join(f'{(i + .5) * ep["length"] / n:.2f}' for i in range(n)); p = d / 'out/preview'; shutil.rmtree(p, ignore_errors=True)
    record(slug, p, f'&scale=.4&times={t}') if use_web(slug, a) else quiet(KIT / 'run.py', '--', slug, 'times', t, p, 40); k = len(t.split(',')); c = min(4, k); w = 480 if ep['size'][0] > ep['size'][1] else 270
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', str(p / '*.jpg'), '-vf', f'scale={w}:-2,tile={c}x{-(-k // c)}:padding=6', '-frames:v', '1', str(d / 'out/preview.jpg')], check=True) if os.name != 'nt' else _sheet_windows(p, d, w, c, k)
    print(f'videos/{slug}/out/preview.jpg   seconds: {t}')


def _sheet_windows(p, d, w, c, k):
    lst = p / 'list.txt'; lst.write_text(''.join(f"file '{x.name}'\n" for x in sorted(p.glob('*.jpg'))))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(lst), '-vf', f'scale={w}:-2,tile={c}x{-(-k // c)}:padding=6', '-frames:v', '1', str(d / 'out/preview.jpg')], check=True)


def open_(slug, *_): ready(slug); subprocess.Popen([blender(), '--factory-startup', '-P', str(KIT / 'run.py'), '--', slug, 'open'])


def render(slug, *a):
    if use_web(slug, a): return render_web(slug, *a)
    d, ep = ready(slug); fast = '--fast' in a; n = round(ep['length'] * 30); p = d / ('out/frames_fast' if fast else 'out/frames'); src = [d / 'scene.py', d / 'script.json', d / 'voice/timing.json', KIT / 'toon.py']
    if p.exists() and any(x.stat().st_mtime > p.stat().st_ctime and x.stat().st_mtime > max((y.stat().st_mtime for y in p.glob('*.jpg')), default=0) for x in src): shutil.rmtree(p)      # the scene changed: draw it again
    p.mkdir(parents=True, exist_ok=True); k = int(os.environ.get('WORKERS', 2 if (os.cpu_count() or 4) < 10 else 3)); t0 = time.time(); step = -(-n // k)
    J = [subprocess.Popen([blender(), '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(KIT / 'run.py'), '--', slug, 'frames', str(i * step + 1), str(min(n, (i + 1) * step)), str(p), '50' if fast else '100'], stdout=open(d / f'out/log{i}.txt', 'w'), stderr=subprocess.STDOUT) for i in range(k)]; have0 = None; said = 1
    try:
        while any(j.poll() is None for j in J):
            time.sleep(1); h = len(list(p.glob('0*.jpg'))); have0 = h if have0 is None else have0; left = (time.time() - t0) / max(1, h - have0) * (n - h) if h > have0 else 0
            if not sys.stdout.isatty():                         # an AI is reading: one line now and then is enough
                if time.time() - t0 > 20 * said: said += 1; print(f'  {h}/{n} pictures', flush=True)
                continue
            print(f'\r\033[K  [{"#" * int(30 * h / n):<30}] {h}/{n} pictures  {f"about {left / 60:.1f} min left" if left else ""}   ', end='', flush=True)
    except KeyboardInterrupt: [j.terminate() for j in J]; raise SystemExit('\nStopped. Run the same line again to carry on.')
    print()
    if any(j.returncode for j in J): raise SystemExit('Blender stopped:\n' + '\n'.join((d / 'out' / f'log{[bool(j.returncode) for j in J].index(True)}.txt').read_text().splitlines()[-12:]))
    film(slug, p, d / ('out/fast.mp4' if fast else 'out/final.mp4'), t0)


def db(p, start=0, sec=None):
    """Average loudness of a file"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(p), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr; m = re.search(r'mean_volume: (-?[\d.]+)', r); return float(m[1]) if m else -20.


def mix(slug):
    """Voice in front, effects below it, music far below, and lower still while somebody talks"""
    d = ROOT / 'videos' / slug; ep = json.loads((d / 'script.json').read_text()); L = ep['length']; I = []; F = []; V = []; X = []
    def add(p, *before): I.extend([*before, '-i', str(p)]); return I.count('-i') - 1
    for l in json.loads((d / 'voice/timing.json').read_text()):
        p = d / 'out/voice' / (l['id'] + '.wav')
        if p.exists(): i = add(p); F.append(f"[{i}]volume={-19 - db(p):.1f}dB,adelay={round(l['start'] * 1000)}[v{i}]"); V.append(f'[v{i}]')
    seen = {}
    for t, name, vol in json.loads((d / 'out/sfx.json').read_text()):
        k = seen[name] = seen.get(name, 0) + 1; p = KIT / 'sounds' / f'{name}_{(k - 1) % 3 + 1}.flac'
        if not p.exists(): raise SystemExit(f'No sound "{name}". Sounds: ' + ', '.join(sorted({x.stem[:-2] for x in (KIT / 'sounds').glob('*.flac')})))
        if t < L: i = add(p); F.append(f'[{i}]aresample=48000,volume={vol * .42:.3f},adelay={round(t * 1000)}[x{i}]'); X.append(f'[x{i}]')
    i = add('anullsrc=r=48000:cl=mono', '-f', 'lavfi', '-t', str(L)); quiet_ = f'[{i}]'; F.append(f'{"".join(V)}{quiet_}amix={len(V) + 1}:normalize=0,asplit[voice][key]'); out = ['[voice]']
    if X: F.append(f'{"".join(X)}amix={len(X)}:normalize=0[fx]'); out.append('[fx]')
    m = ep.get('music'); p = Path(str(m)) if m and (d / str(m)).exists() else None
    if m:
        p = d / m if p else KIT / 'sounds' / f'music_{m}.m4a'                       # a file in the video folder, or one of the kit's tunes
        if not p.exists(): raise SystemExit(f'No music "{m}". Use sneaky, warm, lofi, a file in videos/{slug}/, or "" for none.')
        i = add(p, '-stream_loop', '-1'); F.append(f'[{i}]aresample=48000,pan=mono|c0=c0,volume={-35 - db(p):.1f}dB,atrim=0:{L},afade=t=out:st={max(0, L - 1.5)}:d=1.5[m];[m][key]sidechaincompress=threshold=0.02:ratio=3:attack=40:release=500[music]'); out.append('[music]')
    else: F.append('[key]anullsink')
    F.append(f'{"".join(out)}amix={len(out)}:normalize=0:duration=longest,alimiter=limit=0.89:level=0,atrim=0:{L}[a]'); (d / 'out/mix.txt').write_text(';\n'.join(F))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *I, '-/filter_complex', str(d / 'out/mix.txt'), '-map', '[a]', '-ar', '48000', '-ac', '2', str(d / 'out/mix.wav')], check=True)


CHANNEL = 'https://www.youtube.com/@imdai.living'


def thanks():
    print(f'\nThis kit is a free gift from the YouTube channel IM.DAI. If it helped, please subscribe and like the video:\n  {CHANNEL}')


def film(slug, frames, out, t0):
    d = ROOT / 'videos' / slug; print('  sound ...'); mix(slug)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', str(frames / '%05d.jpg'), '-i', str(d / 'out/mix.wav'), '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(out)], check=True)
    print(f'Done in {(time.time() - t0) / 60:.1f} min: {out.relative_to(ROOT)}  ({out.stat().st_size / 1e6:.1f} MB)'); thanks()


def look(slug, *_):
    """What a viewer would notice: a sheet of pictures from the finished film, how long nothing moves, black pictures, loudness, lines without a voice"""
    d = folder(slug); f = d / 'out/final.mp4'; bad = []
    if not f.exists(): raise SystemExit(f'videos/{slug} is not rendered yet: python3 kit/make.py render {slug}')
    if max((d / x).stat().st_mtime for x in ('script.json', 'scene.js', 'scene.py', 'voice/timing.json') if (d / x).exists()) > f.stat().st_mtime: bad.append('The scene, the script or the voice is newer than the film: render again.')
    I = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration', '-of', 'json', str(f)], capture_output=True, text=True, check=True).stdout); L = float(I['format']['duration']); V = next(x for x in I['streams'] if x['codec_type'] == 'video')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-vf', 'scale=480:-2,freezedetect=n=0.0008:d=1.5,blackdetect=d=0.2:pix_th=0.06', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    at = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', r)]; dur = [float(x) for x in re.findall(r'freeze_duration: ([\d.]+)', r)]
    bad += [f'Nothing moves from {t:.1f} s for {n:.1f} s.' for t, n in zip(at, dur + [L - at[-1]] if len(dur) < len(at) else dur)]
    bad += [f'Black picture from {float(t):.1f} s for {float(n):.1f} s.' for t, n in re.findall(r'black_start:([\d.]+).*?black_duration:([\d.]+)', r)]
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); ep = json.loads((d / 'script.json').read_text()); T_ = json.loads((d / 'voice/timing.json').read_text()); mute = [l['id'] for l in T_ if not (d / 'out/voice' / f"{l['id']}.wav").exists()]
    if mute: bad.append('No voice yet, the timing is a guess.' if len(mute) == len(T_) else 'No voice for: ' + ', '.join(mute))
    if T_ and max(l['end'] for l in T_) > L: bad.append('The last word is cut off: make "length" in script.json longer.')
    if T_ and L - max(l['end'] for l in T_) > 5: bad.append(f"The film runs on for {L - max(l['end'] for l in T_):.1f} s after the last word.")
    n = min(24, max(8, round(L / 1.5))); c = min(6 if V['width'] < V['height'] else 4, n); w = 270 if V['width'] < V['height'] else 480
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(f), '-vf', f'fps={n / L:.5f}:start_time=0,scale={w}:-2,tile={c}x{-(-n // c)}:padding=6', '-frames:v', '1', str(d / 'out/look.jpg')], check=True)
    print(f"videos/{slug}/out/final.mp4   {L:.1f} s   {V['width']} x {V['height']}   {f.stat().st_size / 1e6:.0f} MB   loudness {lufs[-1] if lufs else '?'} LUFS\nvideos/{slug}/out/look.jpg    {n} pictures, one every {L / n:.1f} s")
    print('\n'.join('  !  ' + x for x in bad) if bad else '  OK  no still or black pictures, every line has a voice'); print('Now look at the sheet and listen to the film: a program does not hear a wrong word or see a hand inside a cup.')


def join(name='', *a):
    """Several finished films -> films/NAME.mp4, all at the size, speed and loudness of the first one"""
    fade = next((float(x.split('=')[1]) if '=' in x else .4 for x in a if x.startswith('--fade')), 0); P = []
    for x in a:
        if x.startswith('--'): continue
        p = Path(x) if x.endswith('.mp4') else folder(x) / 'out/final.mp4'
        if not p.exists(): raise SystemExit(f'{x} is not rendered yet: python3 kit/make.py render {x}')
        P.append(p)
    if not name or name.startswith('--') or len(P) < 2: raise SystemExit('Like this: python3 kit/make.py join my-long-film part-01 part-02 [--fade=0.4]')
    info = lambda p: json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,duration', '-of', 'json', str(p)], capture_output=True, text=True, check=True).stdout)['streams']
    V = [next(s for s in info(p) if s['codec_type'] == 'video') for p in P]; w, h = V[0]['width'], V[0]['height']; L = [float(v['duration']) for v in V]; D = [db(p) for p in P]; F = []; I = []
    for i, p in enumerate(P):
        I += ['-i', str(p)]; F.append(f'[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1,setsar=1,fps=30,format=yuv420p,settb=1/30,trim=0:{L[i]},setpts=PTS-STARTPTS[v{i}]')
        F.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={max(-12, min(12, D[0] - D[i])):.1f}dB,apad,atrim=0:{L[i]},asetpts=PTS-STARTPTS[a{i}]')
    if fade:
        t = L[0]; v, s = 'v0', 'a0'
        for i in range(1, len(P)): F += [f'[{v}][v{i}]xfade=transition=fade:duration={fade}:offset={t - fade:.3f}[x{i}]', f'[{s}][a{i}]acrossfade=d={fade}[y{i}]']; v, s = f'x{i}', f'y{i}'; t += L[i] - fade
    else: F.append(''.join(f'[v{i}][a{i}]' for i in range(len(P))) + f'concat=n={len(P)}:v=1:a=1[x][y]'); v, s = 'x', 'y'
    out = ROOT / 'films' / f'{name}.mp4'; out.parent.mkdir(exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', *I, '-filter_complex', ';'.join(F), '-map', f'[{v}]', '-map', f'[{s}]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(out)], check=True)
    m = float(info(out)[0]['duration']); print(f'films/{name}.mp4   {int(m // 60)}:{m % 60:04.1f}   from {len(P)} parts'); thanks()


# ───────── the browser way: a tiny local server that only this computer can reach
def serve(frames=None, state=None):
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    class H(SimpleHTTPRequestHandler):
        extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.json': 'application/json', '.gz': 'application/octet-stream', '.otf': 'font/otf'}
        def __init__(self, *a): super().__init__(*a, directory=str(ROOT))
        def log_message(self, *a): pass
        def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
        def allowed(self): return self.headers.get('Host', '').split(':')[0] in ('127.0.0.1', 'localhost') and not any(x.startswith('.') for x in self.path.split('?')[0].split('/')) and '%' not in self.path.split('?')[0]
        def do_GET(self): super().do_GET() if self.allowed() else self.send_error(404)              # never .env
        def do_HEAD(self): super().do_HEAD() if self.allowed() else self.send_error(404)
        def do_POST(self):
            b = self.rfile.read(int(self.headers.get('Content-Length', 0))); w = self.path.strip('/').split('/')
            if frames is None or not self.allowed(): return self.send_error(404)
            if w[0] == 'frame' and w[1].isdigit(): (frames / f'{w[1]}.jpg').write_bytes(b); state['n'] += 1
            elif w[0] == 'sfx': (frames.parent / 'sfx.json').write_text(json.dumps(json.loads(b)))
            elif w[0] in ('done', 'error'): state[w[0]] = b.decode()
            self.send_response(200); self.send_header('Content-Length', '0'); self.end_headers()
    return ThreadingHTTPServer(('127.0.0.1', 0), H)


def record(slug, frames, extra='', total=0):
    """Open the page in a hidden browser that draws every picture and hands it over"""
    import tempfile, threading
    app = browser()
    if not app: raise SystemExit('The browser way needs Chrome or Edge: https://www.google.com/chrome/')
    if not (ROOT / 'videos' / slug / 'scene.js').exists(): raise SystemExit(f'videos/{slug}/scene.js is missing. The browser way needs it (scene.py is for Blender).')
    frames.mkdir(parents=True, exist_ok=True); state = dict(n=0); s = serve(frames, state); threading.Thread(target=s.serve_forever, daemon=True).start(); t0 = time.time(); said = 1
    prof = tempfile.mkdtemp(prefix='toon-kit-')                               # a fresh, empty browser profile: nothing of yours is used
    j = subprocess.Popen([app, '--headless=new', f'--user-data-dir={prof}', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync', '--disable-background-networking', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--mute-audio', *(['--use-angle=metal'] if sys.platform == 'darwin' else ['--enable-unsafe-swiftshader']), f'http://127.0.0.1:{s.server_port}/kit/web/index.html?video={slug}&record=1{extra}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); last = (0, time.time())
    try:
        while not state.get('done') and not state.get('error'):
            time.sleep(.3); n = state['n']; last = (n, time.time()) if n != last[0] else last
            if j.poll() is not None or time.time() - last[1] > 120: state['error'] = 'the browser stopped or did not answer'
            if total and sys.stdout.isatty(): print(f'\r\033[K  [{"#" * int(30 * n / total):<30}] {n}/{total} pictures   ', end='', flush=True)
            elif total and time.time() - t0 > 20 * said: said += 1; print(f'  {n}/{total} pictures', flush=True)
    finally: j.terminate(); j.wait(); s.shutdown(); shutil.rmtree(prof, ignore_errors=True)
    if state.get('error'): raise SystemExit('\nThe browser page stopped:\n' + state['error'])


def render_web(slug, *a):
    d, ep = ready(slug); fast = '--fast' in a; p = d / ('out/web_fast' if fast else 'out/web'); shutil.rmtree(p, ignore_errors=True); t0 = time.time(); record(slug, p, '&scale=.5' if fast else '', round(ep['length'] * 30)); print()
    film(slug, p, d / ('out/fast.mp4' if fast else 'out/final.mp4'), t0)


def web(slug, *a):
    ready(slug); import webbrowser; s = serve(); u = f'http://127.0.0.1:{s.server_port}/kit/web/index.html?video={slug}'; print(f'{u}\nSpace plays, arrow keys step one picture. Reload the page after a change. Ctrl+C stops.', flush=True)
    if '--no-open' not in a: webbrowser.open(u)
    try: s.serve_forever()
    except KeyboardInterrupt: print()


def models(*a):
    import webbrowser; s = serve(); u = f'http://127.0.0.1:{s.server_port}/index.html'; print(f'{u}\nEvery model in 3D, and the steps to your first film. Ctrl+C stops it.', flush=True)
    if '--no-open' not in a: webbrowser.open(u)
    try: s.serve_forever()
    except KeyboardInterrupt: print()


def model(path, *_):
    before = {p: p.stat().st_mtime for p in ROOT.glob('models/*/*.blend')}; quiet(KIT / 'models.py', '--', 'make', path)
    new_ = [p for p in ROOT.glob('models/*/*.blend') if before.get(p) != p.stat().st_mtime]
    if not new_: raise SystemExit('The script did not call save_model(...).')
    quiet(KIT / 'models.py', '--', 'picture', *[p.stem for p in new_]); quiet(KIT / 'glb.py', '--', *new_); index()
    for p in new_: print(f'{p.relative_to(ROOT)}   picture: models/previews/{p.stem}.jpg')


def index(*_):
    old = {m['id']: m for m in json.loads((ROOT / 'models/index.json').read_text())} if (ROOT / 'models/index.json').exists() else {}
    meta = ROOT / 'models/sizes.json'; size = json.loads(meta.read_text()) if meta.exists() else {}; L = []
    for i, k in sorted({(p.stem, p.parent.name) for e in ('blend', 'js') for p in ROOT.glob(f'models/*/*.{e}')}):
        m = {**old.get(i, {}), 'id': i, 'kind': k, **size.get(i, {})}; m.pop('js', None); L.append({**m, 'js': True} if not (ROOT / f'models/{k}/{i}.blend').exists() else m)
    meta.unlink(missing_ok=True); (ROOT / 'models/index.json').write_text('[\n' + ',\n'.join(' ' + json.dumps(m) for m in L) + '\n]\n')
    T_ = (KIT / 'toon.py').read_text(); names = lambda n: ', '.join(f'`{x}`' for x in re.search(rf"^{n} = '([^']+)'", T_, re.M)[1].split())
    s = ['# Models', '', f'{len(L)} models, all built with code for this kit. Use one with `use(\'id\')`. Size is width x depth x height in metres. Low is the lowest point: a model with low -0.3 has its centre above that, so lift it by 0.3 to stand on the floor.', '',
         '`hero`, `hoodie_kid` and `robot` have a skeleton. Poses: ' + names('POSES') + '. Faces: ' + names('FACES') + ', and `talk()` moves the mouth. In the browser way the people (`boss`, `doug`, `friend_beanie`, `friend_red`, `girl`, `kofi`, `lin`, `maya`, `mom`, `omar`, `raj`, `rosa`, `tess`) can do all of this too. The other characters are figures: move, turn, hop and squash them.', '']
    for k in ('characters', 'environments', 'props'):
        q = [m for m in L if m['kind'] == k]; s += [f'## {k.capitalize()} ({len(q)})', '', '| | id | size | low | moving parts |', '|---|---|---|---|---|']
        s += [f"| <img src=\"models/previews/{m['id']}.jpg\" width=\"96\"> | `{m['id']}` | {' x '.join(f'{v:g}' for v in m.get('size', []))} | {m.get('low', 0) if abs(m.get('low', 0)) > .02 else ''} | {', '.join(m.get('parts', []))} |" for m in q] + ['']
    (ROOT / 'MODELS.md').write_text('\n'.join(s)); pack()


def pack(*_):
    """What a chat needs to write a film for this kit, as files in free-chat/ and as one piece in drop-into-claude.txt. For the free Claude chat: it cannot open a folder."""
    rd = lambda f: (ROOT / f).read_text(encoding='utf-8').strip(); L = json.loads((ROOT / 'models/index.json').read_text())
    size = lambda m: ' x '.join(f'{v:g}' for v in m.get('size', [])); low = lambda m: f", low {m['low']:g}" if abs(m.get('low', 0)) > .02 else ''
    row = lambda m: f"{m['id']}: {size(m)}{low(m)}" + (f". Parts: {', '.join(m['parts'][:12])}" if m.get('parts') else '')
    body = lambda f: re.sub(r'\[([^\]]+)\]\((?!http)[^)]*\)', r'\1', re.sub(r'\A---.*?---\s*', '', rd(f), flags=re.S)); less = lambda t: re.sub(r'(?m)^#', '##', t)      # a link into the folder means nothing in a chat
    js, note = [], ''
    for x in rd('kit/web/toon.js').splitlines():
        if x.startswith(('//', '/**')): note = x if 'export' not in x else ''; continue
        q = re.match(r'export (?:async )?(?:function|const) (\w+)(?: = )?(\(.*?\))(?= (?:\{|=>))', x)
        if q and q[1] not in ('load', 'finish', 'render', 'viewer', 'toon', 'flat', 'now'): js.append((note + '\n' if note else '') + q[1] + q[2])
        note = ''
    def example(slug, about): return f'# Example: {slug}\n\n{about} Learn the pattern, do not copy the story.\n\n## script.json\n\n```json\n' + rd(f'videos/{slug}/script.json') + '\n```\n\n## scene.js\n\n```js\n' + rd(f'videos/{slug}/scene.js') + '\n```' + ''.join(f'\n\n## {x.name} (imported by scene.js)\n\n```js\n{x.read_text(encoding="utf-8").strip()}\n```' for x in sorted((ROOT / 'videos' / slug).glob('*.js')) if x.name != 'scene.js')
    F = {'START': body('rules/chat/START.md') + '\n\n' + less(re.sub(r'## Read first.*?(?=## Always)', '', body('AGENTS.md'), flags=re.S)) + '\n\n' + less(body('SUPPORT.md')),
         'STYLE': body('rules/STYLE.md'),
         'MAKE-A-VIDEO': body('.claude/skills/make-video/SKILL.md') + '\n\n' + less(body('.claude/skills/plan-video/SKILL.md')),
         'MODELS': f'# The {len(L)} models\n\nid: width x depth x height in metres. Low is the lowest point: lift the model by that much to stand it on the floor.\n\n' + rd('MODELS.md').split('\n\n')[2] + ''.join(f'\n\n## {k.capitalize()}\n\n' + '\n'.join(row(m) for m in L if m['kind'] == k) for k in ('characters', 'environments', 'props')),
         'FUNCTIONS': '# Functions for scene.js, with their options\n\n```js\n' + '\n'.join(js) + '\n```',
         'EXAMPLE-STORY': example('robot-coffee', 'A short funny story with two characters. It uses almost everything.'),
         'EXAMPLE-LIGHT': example('campfire', 'Real shadows, lamps, people and hands that touch things.'),
         'EXAMPLE-EXPLAINER': example('inside-volcano', 'A cutaway that explains how something works.'),
         'EXAMPLE-PHONE': example('paper-map', 'A tall film for phones, with a paper map and a line that draws itself.'),
         'PROBLEMS': body('rules/chat/PROBLEMS.md')}
    d = ROOT / 'free-chat'; d.mkdir(exist_ok=True); [x.unlink() for x in d.glob('*.md')]; (d / 'HOW-TO-USE.md').write_text(rd('rules/chat/HOW-TO-USE.md') + '\n', encoding='utf-8')
    for i, (k, t) in enumerate(F.items(), 1): (d / f'{i}-{k}.md').write_text(t + '\n', encoding='utf-8')
    p = ROOT / 'drop-into-claude.txt'; p.write_text('WHAT IF TOON KIT, everything a chat needs, in one file.\nMade by: python3 kit/make.py pack. Do not edit it by hand.\n\n' + '\n\n'.join('=' * 20 + f' {k}\n\n{t}' for k, t in list(F.items())[:7]) + '\n', encoding='utf-8')
    print(f'free-chat/: {len(F)} files, {sum(x.stat().st_size for x in d.glob("[0-9]*.md")) // 1024} KB. {p.name}: {p.stat().st_size // 1024} KB, the first seven in one piece.')


def old_names():
    """Blender remembers the name a rig had when a pose was made. Find such names that no object has any more."""
    if not find_blender(): print('  names inside .blend files not checked (needs Blender)'); return 0
    L = [l for l in quiet(KIT / 'models.py', '--', 'names', *sorted(ROOT.glob('models/*/*.blend'))).splitlines() if l.startswith('OLD ')]; [print('  old name inside a model:', l[4:]) for l in L]; return len(L)


def scan(*_):
    """Keys, passwords, e-mail addresses, home folders. Also looks inside models.
    Your own words: write names that must never be shared into a file called .private_words, one per line (git ignores it)."""
    bad = [(n, re.compile(r, re.I)) for n, r in (('secret key', rb'(sk[-_][a-z0-9_-]{20,}|gh[pousr]_[a-z0-9]{30,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|xox[abp]-[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY)'), ('key in a setting', rb'(api_?key|token|secret|password)["\']?\s*[=:]\s*["\']?[a-z0-9_\-]{20,}'), ('e-mail', rb'[\w.+-]{2,}@(?!users\.noreply)[a-z][\w-]+\.(com|net|org|io|dev|me)\b'), ('home folder', rb'(/Users/|/home/|C:\\Users\\)[\w.-]+'))]; hits = 0; own = ROOT / '.private_words'
    bad += [('private word', re.compile(re.escape(w.strip().encode()), re.I)) for w in (own.read_text().splitlines() if own.exists() else []) if w.strip()]
    fs = [p for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.parts and not {'out', 'films', '__pycache__'} & set(p.relative_to(ROOT).parts) and p.name not in ('.env', '.private_words')]
    for p in fs:
        b = p.read_bytes()
        if b[:2] == b'\x1f\x8b': import gzip; b = gzip.decompress(b)
        if b[:4] == b'\x28\xb5\x2f\xfd':
            try: from compression import zstd; b = zstd.decompress(b)
            except Exception:
                r = subprocess.run(['zstd', '-dcq', str(p)], capture_output=True) if shutil.which('zstd') else None; b = r.stdout if r else b''
                if not b: print('  not looked inside (needs Python 3.14 or zstd):', p.relative_to(ROOT)); continue
        for n, r in bad:
            for m in r.finditer(b): hits += 1; print(f'  {n}: {p.relative_to(ROOT)}: {m[0][:12].decode(errors="replace")}...')
    e = subprocess.run(['git', 'check-ignore', '-q', '.env'], cwd=ROOT).returncode if (ROOT / '.git').exists() else 0
    hits += old_names()
    if e: hits += 1; print('  .env is not ignored by git')
    print(f'{len(fs)} files, {hits} problems'); sys.exit(bool(hits))


if __name__ == '__main__':
    C = dict(check=check, new=new, voice=voice_, preview=preview, open=open_, render=render, model=model, index=index, scan=scan, web=web, join=join, models=models, pack=pack, look=look, take=take)
    if len(sys.argv) < 2 or sys.argv[1] not in C: print(__doc__); sys.exit(1)
    if len(sys.argv) < 3 and sys.argv[1] in ('voice', 'preview', 'open', 'render', 'model', 'web', 'look', 'take'): raise SystemExit(f'Which one? python3 kit/make.py {sys.argv[1]} NAME')
    try: C[sys.argv[1]](*sys.argv[2:])
    except subprocess.CalledProcessError as e: raise SystemExit(f'{e.cmd[0]} stopped with an error.')
