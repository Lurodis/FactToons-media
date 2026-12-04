import sys, json, subprocess, re
sys.path.insert(0, '/tmp/ftw/ed')
import numpy as np
import noisereduce as nr
from sfx import *

def narration_regions(base):
    tts = json.load(open('/tmp/ftw/ft/tts.json')); regs = []
    for k in range(6):
        t = tts[str(base + k)]; off = k*10 + 0.5
        for w, s, e in t['words']: regs.append((s + off, e + off))
    return regs

def denoise_beats(x, beats, profiles):
    y = x.copy(); fade = int(0.06*SR)
    for k in beats:
        a = int((k-1)*10*SR); b = min(len(x), int(k*10*SR)) if k < 6 else len(x)
        seg = hp(x[a:b], 85)
        prof = np.concatenate([hp(x[int(p0*SR):int(p1*SR)], 85) for p0, p1 in profiles[k]])
        clean = nr.reduce_noise(y=seg, sr=SR, y_noise=prof, stationary=True, prop_decrease=0.97)
        w = np.ones(b-a); w[:fade] = np.linspace(0, 1, fade); w[-fade:] = np.linspace(1, 0, fade)
        if k == 6: w[-fade:] = 1
        y[a:b] = x[a:b]*(1-w) + clean*w
    return y

def build(vid, base, char_lines, cleaned, profiles, events, amb_plan, music, music_db=-14, amb_db=-20, out=None):
    x = read(f'/tmp/ftw/ed/v{vid}_orig.wav'); n = len(x); dur = n/SR
    pre = floors(x)
    if cleaned: x = denoise_beats(x, cleaned, profiles)
    narr = narration_regions(base)
    idx = np.zeros(n, bool)
    for a, b in narr: idx[int(a*SR):int(b*SR)] = True
    nrms = np.sqrt(np.mean(x[idx]**2)); npk = np.abs(x[idx]).max()
    speech = narr + char_lines
    # music
    m = music[:n] if len(music) >= n else np.pad(music, (0, n-len(music)))
    m = m/ (np.sqrt(np.mean(m**2))+1e-12) * nrms*db(music_db)
    duck = speech_mask(n, speech); m *= (1 - (1-db(-7))*duck)
    fi = int(1.5*SR); fo = int(2.0*SR); m[:fi] *= np.linspace(0, 1, fi); m[-fo:] *= np.linspace(1, 0, fo)
    # ambience per beat
    amb = np.zeros(n); xf = int(0.3*SR)
    for k, (fn, rel) in amb_plan.items():
        if fn is None: continue
        a = int((k-1)*10*SR); b = n if k == 6 else int(k*10*SR)
        a0 = max(0, a-xf); seg = fn((b-a0)/SR)[:b-a0]*nrms*db(amb_db+rel)
        w = np.ones(len(seg)); w[:xf] = np.linspace(0, 1, xf);
        if k < 6: w[-xf:] = np.linspace(1, 0, xf)
        amb[a0:b] += seg*w
    # one-shots
    fx = np.zeros(n)
    for at, s, g in events: place(fx, s, at, npk*db(-g))
    # protect character lines: no effect energy over them
    if char_lines:
        prot = speech_mask(n, [(a-0.06, b+0.04) for a, b in char_lines], att=0.02, rel=0.04)
        fx *= (1 - prot)
    mix = x + fx + amb + m
    write(f'/tmp/ftw/ed/v{vid}_mix_pre.wav', mix*0.5)
    # two-pass loudnorm
    src = f'/tmp/ftw/ed/v{vid}_mix_pre.wav'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    js = json.loads(r[r.rfind('{'):r.rfind('}')+1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true:print_format=json")
    outp = out or f'/tmp/ftw/ed/v{vid}_mix.wav'
    r2 = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', src, '-af', af, '-ar', '48000', '-ac', '2', outp], capture_output=True, text=True).stderr
    js2 = json.loads(r2[r2.rfind('{'):r2.rfind('}')+1])
    post = read(outp)
    print(f'v{vid} floors orig {pre} -> mixed {floors(post)}')
    print(f"v{vid} loudnorm pass2: out_I {js2['output_i']} out_TP {js2['output_tp']} type {js2['normalization_type']}")
    return outp

def check(vid, path, narr_base, char_lines):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    rows = re.findall(r't:\s*([\d.]+)\s+TARGET.*?M:\s*([-\d.]+)', r)
    summ = r[r.rfind('Summary'):]
    I = re.search(r'I:\s*([-\d.]+) LUFS', summ).group(1); pk = re.search(r'Peak:\s*([-\d.]+) dBFS', summ).group(1)
    narr = narration_regions(narr_base)
    ms = sorted(((float(m), float(t)) for t, m in rows), reverse=True)[:8]
    def where(t):
        c = t-0.2
        if any(a-0.1 <= c <= b+0.1 for a, b in narr): return 'narr'
        if any(a-0.1 <= c <= b+0.1 for a, b in char_lines): return 'char'
        return 'OTHER'
    print(f'v{vid} final I={I} LUFS truepeak={pk} dBFS; loudest momentary: ' + ', '.join(f'{t-0.2:.1f}s {m}({where(t)})' for m, t in ms))
    x = read(path); print(f'v{vid} final floors {floors(x)}')
    # spectrogram
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, tt, S = signal.spectrogram(x, SR, nperseg=2048, noverlap=1024)
    plt.figure(figsize=(16, 4)); plt.pcolormesh(tt, f, 10*np.log10(S+1e-12), shading='auto', vmin=-120, vmax=-30); plt.ylim(0, 12000)
    for k in range(1, 6): plt.axvline(k*10, color='w', lw=0.5)
    plt.title(f'v{vid} spectrogram'); plt.tight_layout(); plt.savefig(f'/tmp/ftw/ed/spec{vid}.png', dpi=60); plt.close()
