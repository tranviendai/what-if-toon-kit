"""Voices. Three ways, pick one per video:
    python3 kit/make.py voice my-video --draft      silent, only guesses the timing (free, good for building the scene)
    drop your own files into videos/my-video/voice/  named after the line ids: a1.wav, a2.mp3, a3.m4a ... then: make.py voice my-video
    python3 kit/make.py voice my-video --eleven     shows how many characters it would cost. Add --yes to really make it.
The ElevenLabs key is read from the ELEVENLABS_API_KEY variable or from a file called .env. It is never printed and never uploaded."""
import base64, hashlib, json, os, re, subprocess, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = ('.wav', '.mp3', '.m4a', '.aac', '.ogg', '.flac', '.aiff')
GAP = .35                      # silence between two lines


def api_key():
    k = os.environ.get('ELEVENLABS_API_KEY', '')
    env = ROOT / '.env'
    if not k and env.exists():
        m = re.search(r'^\s*ELEVENLABS_API_KEY\s*=\s*["\']?([^"\'\s#]+)', env.read_text(), re.M); k = m[1] if m else ''
    return k


def length(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True, check=True).stdout)


def spread(text, seconds):
    """Guess when each word is spoken: long words take longer, full stops make a pause"""
    w = text.split(); c = [len(x) + 2 + 4 * (x[-1] in '.!?') + 2 * (x[-1] in ',:;') for x in w]; t = 0; out = []
    for x, k in zip(w, c): d = seconds * k / sum(c); out.append([x, round(t, 3), round(t + d * .92, 3)]); t += d
    return out


def from_letters(text, a):
    """ElevenLabs gives a time for every letter -> times for words. [whispers] style tags are skipped"""
    out = []; w = ''; s = e = 0; tag = 0
    for c, p, q in zip(a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']):
        if c == '[': tag = 1
        if tag: tag = c != ']'; continue
        if c.isspace():
            if w: out.append([w, round(s, 3), round(e, 3)]); w = ''
        else: s = s if w else p; w += c; e = q
    return out + ([[w, round(s, 3), round(e, 3)]] if w else [])


def eleven(todo, ep, yes):
    n = sum(len(l['text']) for _, l in todo); print(f'{len(todo)} new lines, {n} characters (ElevenLabs bills about 0.5 to 1 credit per character, depending on the model).')
    if not n: return
    if not yes: raise SystemExit('Nothing was made. Add --yes when you are fine with that.')
    k = api_key()
    if not k: raise SystemExit('No key found. Copy .env.example to .env and put your own ElevenLabs key in it. Never paste the key into a chat.')
    voice = ep.get('voice_id')
    if not voice: raise SystemExit('Put the "voice_id" of the voice you picked on elevenlabs.io into script.json.')
    for p, l in todo:
        body = json.dumps(dict(text=l['text'], model_id=ep.get('voice_model', 'eleven_flash_v2_5'))).encode()
        q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128', body, {'xi-api-key': k, 'Content-Type': 'application/json'})
        try: r = json.load(urllib.request.urlopen(q, timeout=120))
        except urllib.error.HTTPError as e: raise SystemExit(f'ElevenLabs answered {e.code}: ' + e.read().decode(errors='replace')[:300].replace(k, '(key)'))
        p.with_suffix('.mp3').write_bytes(base64.b64decode(r['audio_base64'])); p.with_suffix('.json').write_text(json.dumps(from_letters(l['text'], r['alignment']))); print('made', l['id'])


def run(slug, draft=False, use_eleven=False, yes=False):
    d = ROOT / 'videos' / slug; ep = json.loads((d / 'script.json').read_text()); v = d / 'voice'; v.mkdir(exist_ok=True); w = d / 'out/voice'; w.mkdir(parents=True, exist_ok=True)
    # one cached file per text: a changed line is made again, the others are not paid twice
    cache = lambda l: v / 'eleven' / f"{l['id']}_{hashlib.sha1((l['text'] + ep.get('voice_id', '') + ep.get('voice_model', '')).encode()).hexdigest()[:8]}"
    if use_eleven:
        (v / 'eleven').mkdir(exist_ok=True); eleven([(cache(l), l) for l in ep['lines'] if not cache(l).with_suffix('.mp3').exists()], ep, yes)
    out = []; t = ep.get('first_line_at', .3)
    for l in ep['lines']:
        own = next((v / (l['id'] + k) for k in KINDS if (v / (l['id'] + k)).exists()), None); c = cache(l).with_suffix('.mp3'); src = None if draft else own or (c if c.exists() else None); wav = w / (l['id'] + '.wav'); wav.unlink(missing_ok=True)
        if src:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', str(wav)], check=True); sec = length(wav); words = json.loads(c.with_suffix('.json').read_text()) if src == c else spread(l['text'], sec)
        else:
            sec = max(.8, len(l['text']) / 14.5); words = spread(l['text'], sec)
            if not draft: print(f"{l['id']}: no recording yet, timing is a guess")
        t = max(t, l.get('at', 0)); out.append(dict(id=l['id'], start=round(t, 3), end=round(t + sec, 3), words=[[x, round(t + a, 3), round(t + b, 3)] for x, a, b in words])); t += sec + l.get('gap', GAP)
    (v / 'timing.json').write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(f'timing.json: {len(out)} lines, last word at {out[-1]["end"]:.1f} s, video length {ep["length"]} s')
    if out[-1]['end'] > ep['length']: print('The voice is longer than the video: raise "length" in script.json.')
