"""picture.mp4 (full DUR) + mix.wav -> final master.
Adds the 0.25 s whip/glitch tail that lands exactly on Frame 1 (seamless loop), two-pass loudnorm to -14.5 LUFS / -1.5 dBTP,
H.264 High (CRF 14, tune animation, capped 20 Mb/s; input must be native 1080x1920, no scaling), yuv420p, faststart.  python3 tools/finish.py picture.mp4 mix.wav DUR out.mp4"""
import sys, json, subprocess
pic, wav, DUR, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
GRADE = (sys.argv[5].strip() + ',') if len(sys.argv) > 5 and sys.argv[5].strip() else ''   # optional per-episode colour grade (episode.json "grade")
W = 0.25; T0 = DUR - W
def run(a): subprocess.run(a, check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
af = (f"loudnorm=I=-14.5:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
# A = picture until T0; B = frame 1 held for W. xfade slideleft over W, then a horizontal smear + RGB split on all but the last 2 frames.
_wh = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",pic],capture_output=True,text=True).stdout.strip()
if _wh != "1080,1920": sys.exit(f"finish.py: picture is {_wh}, expected native 1080,1920 (never upscale or downscale)")
fc = (f"[0:v]fps=30,{GRADE}trim=0:{DUR},setpts=PTS-STARTPTS,split[a0][b0];"
      f"[b0]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={W + .2}[b];"
      f"[a0][b]xfade=transition=slideleft:duration={W - 2 / 30:.4f}:offset={T0:.4f}[x];"
      f"[x]trim=0:{DUR},gblur=sigma=26:sigmaV=0.01:enable='between(t,{T0:.3f},{DUR - .07:.3f})',"
      f"rgbashift=rh=14:bh=-14:enable='between(t,{T0:.3f},{DUR - .07:.3f})',format=yuv420p[v]")
run(['ffmpeg', '-y', '-loglevel', 'error', '-i', pic, '-i', wav, '-filter_complex', fc, '-map', '[v]', '-map', '1:a',
     '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-crf', '14', '-tune', 'animation', '-maxrate', '20M', '-bufsize', '40M', '-r', '30',
     '-af', af, '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', out])
print('master', out)
