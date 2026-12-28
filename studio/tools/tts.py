"""Generate only the MISSING voice lines with Kokoro (free, Apache-2.0, runs on CPU; model from GitHub Releases).
python3 tools/tts.py episodes/<id>"""
import sys, os, json, urllib.request
ep_dir = sys.argv[1]; ep = json.load(open(os.path.join(ep_dir, 'episode.json')))
vo_dir = os.path.join(ep_dir, 'audio', 'vo'); os.makedirs(vo_dir, exist_ok=True)
todo = [v for v in ep['vo'] if not os.path.exists(os.path.join(vo_dir, v['key'] + '.wav'))]
if not todo: print('tts: all voice lines present'); sys.exit(0)
cache = os.path.expanduser('~/.cache/kokoro'); os.makedirs(cache, exist_ok=True)
BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
    if not os.path.exists(os.path.join(cache, f)):
        print('downloading', f); urllib.request.urlretrieve(BASE + f, os.path.join(cache, f))
import soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(os.path.join(cache, 'kokoro-v1.0.onnx'), os.path.join(cache, 'voices-v1.0.bin'))
for v in todo:
    a, sr = k.create(v['text'], voice=v['voice'], speed=v['speed'], lang='en-us')
    sf.write(os.path.join(vo_dir, v['key'] + '.wav'), a, sr); print('tts', v['key'], round(len(a) / sr, 2), 's')
