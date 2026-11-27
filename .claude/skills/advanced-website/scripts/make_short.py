#!/usr/bin/env python3
"""Cut a vertical 720x1280 short-form edit (Reels/TikTok/Shorts) from source clips with
the things short-form job posts ask for: a hook in the first 1-2 s, fast cuts with punch-in
zooms, bold word-group captions, a retention progress bar, and sound (clip audio + generated
whooshes/booms/risers, optional synth beat).

Usage: python3 make_short.py spec.json
spec = {
  "src": "/path/to/clips", "out": "/path/out.mp4",
  "mode": "fill" | "fit",              # fit = 4:5 or 16:9 source over its own blurred fill
  "clip_audio": 0.8,                    # 0 to mute source audio
  "beat": {"bpm": 120, "gain": 0.5},   # optional synth beat (kick + hat)
  "accent": "0xe1131b",
  "caption_y": 0.64,                    # caption centre as a fraction of height
  "shots": [["clip.mp4", start, dur, zoom], ...],
  "captions": [[t0, t1, "TEXT\\nLINE 2", "white"|"red"|"hook"], ...],
  "sfx": [[t, "whoosh"|"boom"|"riser"|"pop"], ...],
  "end": {"dur": 1.5, "title": "...", "sub": "..."}   # optional end card
}"""
import json, os, subprocess, sys, shutil

FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FM = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
W, H, FPS, SR = 720, 1280, 30, 44100

def run(args):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + args, check=True)

def has_audio(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return bool(r.stdout.strip())

def main(spec_path):
    S = json.load(open(spec_path))
    out = S['out']; work = out[:-4] + '_work'; shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    acc = S.get('accent', '0xe1131b'); vol = S.get('clip_audio', 0.8)
    segs = []
    # 1. shots -> uniform segments (video + stereo audio)
    for i, (clip, st, dur, zoom) in enumerate(S['shots']):
        src = os.path.join(S['src'], clip); o = f'{work}/s{i:02d}.mp4'
        zw, zh = int(W * zoom) // 2 * 2, int(H * zoom) // 2 * 2
        if S.get('mode') == 'fit':
            fg_w = int(W * zoom) // 2 * 2
            vf = (f"[0:v]fps={FPS},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.25[bg];"
                  f"[b]scale={fg_w}:-2,setsar=1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+60,setsar=1[v]")
        else:
            vf = f"[0:v]fps={FPS},scale={zw}:{zh}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v]"
        if has_audio(src) and vol > 0:
            af = f"[0:a]aresample={SR},aformat=channel_layouts=stereo,volume={vol}[a]"; ain = []
        else:
            af = f"[1:a]aformat=channel_layouts=stereo[a]"; ain = ['-f', 'lavfi', '-t', str(dur), '-i', f'anullsrc=r={SR}:cl=stereo']
        run(['-ss', str(st), '-t', str(dur), '-i', src] + ain + ['-filter_complex', vf + ';' + af, '-map', '[v]', '-map', '[a]',
             '-t', str(dur), '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', str(SR), '-ac', '2', o])
        segs.append(o)
    if S.get('end'):
        e = S['end']; o = f'{work}/end.mp4'
        open(f'{work}/et.txt', 'w').write(e['title']); open(f'{work}/es.txt', 'w').write(e.get('sub', ''))
        run(['-f', 'lavfi', '-t', str(e['dur']), '-i', f'color=c=0x0a0808:s={W}x{H}:r={FPS}', '-f', 'lavfi', '-t', str(e['dur']), '-i', f'anullsrc=r={SR}:cl=stereo',
             '-vf', f"drawbox=x=(iw-120)/2:y=ih/2-110:w=120:h=8:color={acc}:t=fill,drawtext=fontfile={FB}:textfile={work}/et.txt:fontsize=64:fontcolor=white:x=(w-tw)/2:y=h/2-70,"
                    f"drawtext=fontfile={FM}:textfile={work}/es.txt:fontsize=30:fontcolor=0xd8cfcb:x=(w-tw)/2:y=h/2+20",
             '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', str(SR), '-ac', '2', '-shortest', o])
        segs.append(o)
    open(f'{work}/list.txt', 'w').write(''.join(f"file '{s}'\n" for s in segs))
    run(['-f', 'concat', '-safe', '0', '-i', f'{work}/list.txt', '-c', 'copy', f'{work}/base.mp4'])
    D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{work}/base.mp4'], capture_output=True, text=True).stdout)

    # 2. captions + progress bar
    cy = S.get('caption_y', 0.64); chain = []
    for k, (t0, t1, text, style) in enumerate(S['captions']):
        lines = text.split('\n'); big = style == 'hook'; fs = 66 if big else 62
        color = 'white' if style in ('white', 'hook') else acc
        lh = int(fs * 1.12); top = int(H * cy - lh * len(lines) / 2)
        for j, line in enumerate(lines):
            fn = f'{work}/c{k}_{j}.txt'; open(fn, 'w').write(line)
            box = f":box=1:boxcolor={acc}@0.95:boxborderw=14" if (big and j == len(lines) - 1) else ''
            # quick scale-in pop: font grows from 88% to 100% over 0.08 s
            size = f"'{fs}*min(1,0.88+1.5*(t-{t0}))'"
            chain.append(f"drawtext=fontfile={FB}:textfile={fn}:fontsize={size}:fontcolor={color}:borderw=6:bordercolor=black@0.9{box}"
                         f":x=(w-tw)/2:y={top + j * lh}:enable='between(t,{t0},{t1})'")
    chain.append(f"drawbox=x=0:y=ih-10:w='iw*t/{D:.3f}':h=10:color={acc}@0.95:t=fill")
    vf = ','.join(chain)

    # 3. sound: clip audio + generated sfx + optional beat
    ins = ['-i', f'{work}/base.mp4']; parts = []; n = 1
    gens = {'whoosh': f"anoisesrc=d=0.45:c=pink:r={SR}:a=0.5,highpass=f=900,lowpass=f=6000,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.2",
            'boom': f"aevalsrc='0.9*sin(2*PI*(38+70*exp(-6*t))*t)*exp(-3.2*t)':d=1.4:s={SR}",
            'riser': f"anoisesrc=d=1.6:c=white:r={SR}:a=0.35,highpass=f=1500,afade=t=in:d=1.5:curve=exp",
            'pop': f"aevalsrc='0.6*sin(2*PI*880*t)*exp(-30*t)':d=0.2:s={SR}"}
    for t, kind in S.get('sfx', []):
        ins += ['-f', 'lavfi', '-i', gens[kind]]
        ms = int(t * 1000); parts.append(f"[{n}:a]aformat=channel_layouts=stereo,aresample={SR},adelay={ms}|{ms}[x{n}]"); n += 1
    if S.get('beat'):
        bpm = S['beat']['bpm']; g = S['beat'].get('gain', 0.5); p = 60 / bpm
        ins += ['-f', 'lavfi', '-i', f"aevalsrc='{g}*(0.9*sin(2*PI*52*t)*exp(-14*mod(t,{p}))+0.18*(random(0)*2-1)*exp(-45*mod(t+{p/2},{p})))':d={D:.2f}:s={SR}"]
        parts.append(f"[{n}:a]aformat=channel_layouts=stereo,afade=t=out:st={D-0.6:.2f}:d=0.6[x{n}]"); n += 1
    mix = ''.join(f'[x{i}]' for i in range(1, n))
    af = ';'.join(parts + [f"[0:a]{mix}amix=inputs={n}:normalize=0:duration=first,alimiter=limit=0.9[a]"]) if n > 1 else '[0:a]anull[a]'
    run(ins + ['-filter_complex', f"[0:v]{vf}[v];{af}", '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow',
               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out])
    run(['-ss', '0.6', '-i', out, '-frames:v', '1', '-vf', 'scale=540:-2', '-c:v', 'libwebp', '-quality', '80', out[:-4] + '-poster.webp'])
    shutil.rmtree(work, ignore_errors=True)
    print(out, f'{D:.1f}s', f'{os.path.getsize(out)/1e6:.1f} MB')

if __name__ == '__main__':
    main(sys.argv[1])
