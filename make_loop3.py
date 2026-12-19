# Loop v3 for DJ ALSTRO: every shot shows him (or the full EUPHORIA floor), nothing upscaled.
# phone: photos cropped around his face. desk: every shot is the full photo/video in the middle,
# with a blurred copy of itself behind it. python3 make_loop3.py phone|desk
import subprocess, sys
from PIL import Image, ImageFilter, ImageEnhance

MODE = sys.argv[1]
W, H = (720, 1280) if MODE == 'phone' else (1280, 720)
FPS, P, V = 30, 2.0, 4.5
S, T = 'src/', f'tmp/l3_{MODE}_'
# photo: (name, phone crop center x, center y, crop size as fraction of the largest 9:16 crop)
SHOTS = [('v', 4.5), ('i', 'p6_crowd', .50, .50, 1.0), ('i', 'p1_cap', .64, .40, .80), ('v', 20.0),
         ('i', 'p3_profile', .62, .50, 1.0), ('i', 'p4_glasses', .55, .50, 1.0), ('v', 33.0)]
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
def run(c): subprocess.run(c, check=True, stderr=subprocess.DEVNULL)

def still(name, cx, cy, sc):
    im = Image.open(S + name + '.jpg').convert('RGB'); iw, ih = im.size
    if MODE == 'phone':
        ar = W / H
        cw, ch = (ih * ar, ih) if iw / ih > ar else (iw, iw / ar)
        cw, ch = int(cw * sc), int(ch * sc)
        x = int(min(max(cx * iw - cw / 2, 0), iw - cw)); y = int(min(max(cy * ih - ch / 2, 0), ih - ch))
        return im.crop((x, y, x + cw, y + ch)).resize((W * 2, H * 2), Image.LANCZOS)
    # desk: whole photo at full height in the middle, blurred copy behind
    bg = im.resize((W // 4, int(W / 4 * ih / iw))); top = (bg.height - H // 4) // 2
    bg = bg.crop((0, max(top, 0), W // 4, max(top, 0) + H // 4)).filter(ImageFilter.GaussianBlur(6))
    bg = ImageEnhance.Brightness(bg.resize((W * 2, H * 2), Image.BILINEAR)).enhance(.55)
    fh = H * 2; fw = int(iw * fh / ih); fg = im.resize((fw, fh), Image.LANCZOS)
    bg.paste(fg, ((W * 2 - fw) // 2, 0)); return bg

def img(i, name, cx, cy, sc, way):
    p = f'{T}{i}.png'; still(name, cx, cy, sc).save(p)
    n = int(P * FPS); z = f"1+0.05*on/{n}" if way else f"1.05-0.05*on/{n}"
    vf = (f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          + ("eq=brightness=-0.05:saturation=0.92," if name == 'p6_crowd' else "") + "setsar=1,format=yuv420p")
    out = f'{T}{i}.mp4'; run(['ffmpeg', '-y', '-loop', '1', '-i', p, '-vf', vf, '-frames:v', str(n), *ENC, out]); return out

def vid(i, start):
    out = f'{T}{i}.mp4'
    if MODE == 'phone':
        fc = f"scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p"
        run(['ffmpeg', '-y', '-ss', str(start), '-i', S + 'reel.mp4', '-t', str(V), '-an', '-vf', fc, *ENC, out])
    else:
        fc = (f"[0:v]split[a][b];[a]scale=320:180:force_original_aspect_ratio=increase,crop=320:180,boxblur=12:2,"
              f"eq=brightness=-0.1:saturation=1.15,scale={W}:{H}[bg];[b]scale=-2:{H}:flags=lanczos[fg];"
              f"[bg][fg]overlay=(W-w)/2:0,setsar=1,format=yuv420p")
        run(['ffmpeg', '-y', '-ss', str(start), '-i', S + 'reel.mp4', '-t', str(V), '-an', '-filter_complex', fc, *ENC, out])
    return out

files = [vid(i, s[1]) if s[0] == 'v' else img(i, *s[1:], i % 2) for i, s in enumerate(SHOTS)]
inp = sum([['-i', f] for f in files], [])
fc = ''.join(f'[{k}:v]' for k in range(len(files))) + f'concat=n={len(files)}:v=1[o]'
out = f'site/v/loop3-{MODE}.mp4'
run(['ffmpeg', '-y', *inp, '-filter_complex', fc, '-map', '[o]', '-c:v', 'libx264', '-preset', 'medium',
     '-crf', '24', '-maxrate', '2.2M', '-bufsize', '4.4M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', out])
run(['ffmpeg', '-y', '-i', out, '-frames:v', '1', '-q:v', '3', f'site/v/poster3-{MODE}.jpg'])
print(out)
