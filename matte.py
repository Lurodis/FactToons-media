"""Path B: burn the HTML overlay into a video that lives on fal, without downloading it.

fal-ai/workflow-utilities/blend-video blends the two videos plane by plane in YUV
(tested 4 Dec 2026). So the overlay is split into two "matte" videos whose raw
Y/U/V planes are crafted so that two blends give an exact alpha composite:

    pass 1  blend_mode multiply  (top = <prefix>_mask.mp4)  ->  base * (1 - a)
    pass 2  blend_mode addition  (top = <prefix>_prem.mp4)  ->  + overlay * a

The matte videos look strange if you play them; that is expected.
blend-video DROPS the audio, so re-add it afterwards with ffmpeg-api/compose.

Usage:
  python3 matte.py build overlay.html DURATION PREFIX [W H]
      W H must equal the fal video's size (fal-ai/ffmpeg-api/metadata), usually 720 1280.
      DURATION: make it at least the video's duration (+0.5 s); blend uses shortest=true.
  python3 matte.py sheet overlay.html T1,T2,... frame1.png,frame2.png,... out.jpg
      Composites the overlay at each time over the given still frames (e.g. the PNG
      previews inspect_images saves locally, or keyframes) for placement checks,
      with TikTok safe-zone guides.
"""
import io, sys, subprocess, numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

FPS = 24


def _page(p, html):
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto('file://' + html)
    pg.evaluate('document.fonts.ready.then(()=>true)')
    pg.evaluate('Promise.all([...document.fonts].map(f=>f.load())).then(()=>true)')
    pg.wait_for_timeout(400)
    return b, pg


def _shot(pg, t):
    pg.evaluate(f'render({t})')
    return Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')


def build(html, dur, prefix, W=720, H=1280, t0=0.0):
    n = int(round(dur * FPS))

    def enc(name):
        return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p',
                                 '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                                 '-crf', '4', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709',
                                 '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', name],
                                stdin=subprocess.PIPE)

    def half(x):
        return x.reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3))

    q = lambda x: np.clip(np.rint(x), 0, 255).astype(np.uint8).tobytes()
    fm, fp = enc(prefix + '_mask.mp4'), enc(prefix + '_prem.mp4')
    with sync_playwright() as p:
        b, pg = _page(p, html)
        for i in range(n):
            im = _shot(pg, t0 + i / FPS)
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
            a = np.asarray(im).astype(np.float64) / 255.0
            R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
            # BT.709 limited range, matching the fal videos
            Y = 16 + 219 * (0.2126 * R + 0.7152 * G + 0.0722 * B)
            Cb = 128 + 224 * (-0.114572 * R - 0.385428 * G + 0.5 * B)
            Cr = 128 + 224 * (0.5 * R - 0.454153 * G - 0.045847 * B)
            Ah = half(A)
            fm.stdin.write(q(255 * (1 - A)) + q(255 * (1 - Ah)) + q(255 * (1 - Ah)))
            fp.stdin.write(q(Y * A) + q(half(Cb * A)) + q(half(Cr * A)))
        b.close()
    for f in (fm, fp):
        f.stdin.close(); f.wait()
    print('matte', prefix, n, 'frames', f'{W}x{H}')


def sheet(html, times, frames, out, scale=0.4):
    tiles = []
    with sync_playwright() as p:
        b, pg = _page(p, html)
        for t, fr in zip(times, frames):
            base = Image.open(fr).convert('RGBA').resize((1080, 1920), Image.LANCZOS)
            base.alpha_composite(_shot(pg, t))
            d = ImageDraw.Draw(base)
            d.rectangle([0, 0, 1079, 192], outline=(255, 0, 255), width=3)
            d.rectangle([0, 1536, 1079, 1919], outline=(255, 0, 255), width=3)
            d.line([(918, 0), (918, 1919)], fill=(255, 0, 255), width=3)
            d.text((20, 1880), f'{t:.2f}s', fill=(0, 255, 0))
            tiles.append(base.resize((int(1080 * scale), int(1920 * scale))))
        b.close()
    w, h = tiles[0].size; cols = min(len(tiles), 5); rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * w + (cols - 1) * 6, rows * h + (rows - 1) * 6), 'white')
    for i, im in enumerate(tiles):
        sh.paste(im.convert('RGB'), ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    sh.save(out, quality=85)


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        a = sys.argv[2:]
        W, H = (int(a[3]), int(a[4])) if len(a) > 4 else (720, 1280)
        build(a[0], float(a[1]), a[2], W, H)
    else:
        sheet(sys.argv[2], [float(x) for x in sys.argv[3].split(',')], sys.argv[4].split(','), sys.argv[5])
