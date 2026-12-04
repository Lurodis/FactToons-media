import sys, subprocess, io, time, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

FPS = 24

def frame_at(src, t):
    png = subprocess.run(['ffmpeg', '-loglevel', 'error', '-noautorotate', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1',
                          '-vf', 'scale=1094:1920,crop=1080:1920', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                         capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGBA')

def test(html, src, times, out, guides=True, scale=0.4):
    tiles = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + os.path.abspath(html))
        pg.evaluate('document.fonts.ready.then(()=>true)'); pg.evaluate('Promise.all([...document.fonts].map(f=>f.load())).then(()=>true)'); pg.wait_for_timeout(400)
        for t in times:
            pg.evaluate(f'render({t})')
            ov = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')
            fr = frame_at(src, t)
            fr.alpha_composite(ov)
            if guides:
                d = ImageDraw.Draw(fr)
                d.rectangle([0, 0, 1079, 192], outline=(255, 0, 255), width=3)
                d.rectangle([0, 1536, 1079, 1919], outline=(255, 0, 255), width=3)
                d.line([(918, 0), (918, 1919)], fill=(255, 0, 255), width=3)
                d.text((20, 1880), f'{t:.2f}s', fill=(0, 255, 0))
            tiles.append(fr.resize((int(1080 * scale), int(1920 * scale))))
        b.close()
    n = len(tiles); w, h = tiles[0].size
    cols = min(n, 5); rows = (n + cols - 1) // cols
    sheet = Image.new('RGB', (cols * w + (cols - 1) * 6, rows * h + (rows - 1) * 6), 'white')
    for i, im in enumerate(tiles):
        sheet.paste(im.convert('RGB'), ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    sheet.save(out, quality=85)

def full(html, src, audio, out, dur, crf=20):
    n = int(round(dur * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-noautorotate', '-i', src,
           '-f', 'image2pipe', '-framerate', str(FPS), '-vcodec', 'png', '-i', '-',
           '-i', audio,
           '-filter_complex', '[0:v]scale=1094:1920,crop=1080:1920,setsar=1[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p[v]',
           '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', '-shortest', out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + os.path.abspath(html))
        pg.evaluate('document.fonts.ready.then(()=>true)'); pg.evaluate('Promise.all([...document.fonts].map(f=>f.load())).then(()=>true)'); pg.wait_for_timeout(400)
        for i in range(n):
            pg.evaluate(f'render({i / FPS})')
            ff.stdin.write(pg.screenshot(omit_background=True))
        b.close()
    ff.stdin.close(); ff.wait()
    print('rendered', out, n, 'frames in', round(time.time() - t0), 's', 'rc', ff.returncode)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'test':
        test(sys.argv[2], sys.argv[3], [float(x) for x in sys.argv[4].split(',')], sys.argv[5])
    else:
        full(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], float(sys.argv[6]))
