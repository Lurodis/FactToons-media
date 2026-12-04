import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
rng = np.random.default_rng(7)

def db(x): return 10 ** (x / 20)
def t_(d): return np.arange(int(d * SR)) / SR
def env_exp(d, tau, att=0.004):
    t = t_(d); e = np.exp(-t / tau)
    a = int(att * SR)
    if a > 0: e[:a] *= np.linspace(0, 1, a)
    return e
def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def lp(x, f, order=2):
    sos = signal.butter(order, f, btype='low', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def hp(x, f, order=2):
    sos = signal.butter(order, f, btype='high', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def norm(x, peak=1.0):
    m = np.abs(x).max() + 1e-12; return x / m * peak
def noise(d): return rng.standard_normal(int(d * SR))

# ---- one-shots (peak-normalised to 1) ----
def plink(f=1800, d=0.35):
    t = t_(d); x = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2.01*f*t) + 0.15*np.sin(2*np.pi*3.02*f*t)
    return norm(x * env_exp(d, 0.07, 0.002))
def pop(f0=900, f1=300, d=0.12):
    t = t_(d); ph = 2*np.pi*np.cumsum(np.linspace(f0, f1, len(t)))/SR
    return norm(np.sin(ph) * env_exp(d, 0.03, 0.001))
def tick(f=3200, d=0.04):
    t = t_(d); x = np.sin(2*np.pi*f*t)*env_exp(d, 0.006, 0.0005) + 0.5*hp(noise(d), 3000)*env_exp(d, 0.004, 0.0003)
    return norm(x)
def bell(f=1320, d=1.6, tau=0.5):
    t = t_(d); parts = [(1, 1), (2.76, 0.45), (5.4, 0.25), (8.93, 0.12)]
    x = sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/(tau/(1+0.6*i))) for i, (r, a) in enumerate(parts))
    a = int(0.002*SR); x[:a] *= np.linspace(0, 1, a)
    return norm(x)
def sparkle(n=7, f0=2200, d=1.2, spread=0.5):
    out = np.zeros(int(d*SR))
    for i in range(n):
        s = bell(f0*2**(rng.uniform(0, 1.2)), d=0.6, tau=0.18) * rng.uniform(0.4, 1)
        o = int(rng.uniform(0, spread)*SR); m = min(len(s), len(out)-o); out[o:o+m] += s[:m]
    return norm(out)
def whoosh(d=0.7, f0=300, f1=3000, peak_at=0.6):
    n = int(d*SR); x = noise(d); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        fr = i/n; f = f0*(f1/f0)**fr
        out[i:i+seg] = bp(x[max(0, i-2048):i+seg], max(40, f*0.6), min(20000, f*1.4))[-len(out[i:i+seg]):]
    tt = np.linspace(0, 1, n); e = np.where(tt < peak_at, (tt/peak_at)**2, np.exp(-(tt-peak_at)*9))
    return norm(out*e)
def riser(d=1.4, f0=300, f1=1400):
    t = t_(d); ph = 2*np.pi*np.cumsum(np.geomspace(f0, f1, len(t)))/SR
    x = 0.6*np.sin(ph) + 0.4*np.sin(2*ph) + 0.25*bp(noise(d), 1500, 6000)
    e = np.linspace(0, 1, len(t))**2.2
    return norm(x*e)
def thump(f=70, d=0.45):
    t = t_(d); ph = 2*np.pi*np.cumsum(np.linspace(f*2.2, f, len(t)))/SR
    x = np.sin(ph)*env_exp(d, 0.12, 0.002) + 0.35*lp(noise(d), 1800)*env_exp(d, 0.03, 0.001)
    return norm(x)
def stamp():
    return norm(thump(80, 0.5) + 0.5*np.pad(lp(noise(0.08), 4000)*env_exp(0.08, 0.02, 0.001), (0, int(0.42*SR))))
def ping(f=1150, d=1.8, echo=True):
    t = t_(d); x = np.sin(2*np.pi*f*t)*np.exp(-t/0.35) + 0.3*np.sin(2*np.pi*2*f*t)*np.exp(-t/0.15)
    a = int(0.003*SR); x[:a] *= np.linspace(0, 1, a)
    if echo:
        o = int(0.42*SR); x[o:] += 0.35*x[:-o]
    return norm(x)
def bubbles(d=0.8, n=6):
    out = np.zeros(int(d*SR))
    for i in range(n):
        f0 = rng.uniform(500, 1100); dd = rng.uniform(0.04, 0.09); t = t_(dd)
        ph = 2*np.pi*np.cumsum(np.linspace(f0, f0*2.2, len(t)))/SR
        s = np.sin(ph)*np.sin(np.pi*np.arange(len(t))/len(t))
        o = int(rng.uniform(0, d-dd)*SR); out[o:o+len(s)] += s*rng.uniform(0.4, 1)
    return norm(out)
def splash(d=0.6):
    return norm(bp(noise(d), 400, 6000)*env_exp(d, 0.16, 0.01))
def crunch(d=0.35, n=9):
    out = np.zeros(int(d*SR))
    for i in range(n):
        dd = rng.uniform(0.01, 0.03); s = bp(noise(dd), 1500, 7000)*env_exp(dd, dd/3, 0.0005)
        o = int(rng.uniform(0, d-dd)*SR); out[o:o+len(s)] += s*rng.uniform(0.4, 1)
    return norm(out)
def zap(d=0.25, f=220):
    t = t_(d); x = np.sign(np.sin(2*np.pi*f*t + 6*np.sin(2*np.pi*31*t)))*0.5 + 0.5*bp(noise(d), 2000, 8000)
    x = lp(x, 5000)
    return norm(x*env_exp(d, 0.06, 0.002))
def squish(d=0.4):
    t = t_(d); ph = 2*np.pi*np.cumsum(np.linspace(180, 90, len(t)))/SR
    x = np.sin(ph)*0.6 + 0.6*lp(noise(d), 700)
    return norm(x*np.sin(np.pi*np.minimum(1, t/d))**1.5)
def boing(d=0.5):
    t = t_(d); f = 220 + 160*np.sin(2*np.pi*9*t)*np.exp(-t/0.15)
    ph = 2*np.pi*np.cumsum(f)/SR
    return norm(np.sin(ph)*env_exp(d, 0.18, 0.003))
def snowstep(d=0.18):
    return norm(bp(noise(d), 800, 5000)*env_exp(d, 0.05, 0.01))

# ---- ambiences (unit RMS) ----
def unit_rms(x): return x / (np.sqrt(np.mean(x**2)) + 1e-12)
def wind(d):
    x = lp(noise(d), 700); x = hp(x, 80)
    lfo = 0.6 + 0.4*np.sin(2*np.pi*0.13*t_(d) + 1.3)*np.sin(2*np.pi*0.07*t_(d))
    return unit_rms(x*lfo)
def fire(d):
    base = lp(noise(d), 400)*0.5
    out = base.copy()
    for i in range(int(d*14)):
        dd = rng.uniform(0.004, 0.02); s = hp(noise(dd), 1500)*env_exp(dd, dd/3, 0.0003)
        o = int(rng.uniform(0, d-dd)*SR); out[o:o+len(s)] += s*rng.uniform(0.5, 3)
    return unit_rms(out)
def ocean(d):
    x = lp(noise(d), 900); sw = 0.55 + 0.45*np.sin(2*np.pi*0.11*t_(d))**2
    return unit_rms(hp(x, 60)*sw)
def underwater(d):
    x = lp(noise(d), 300); x = hp(x, 40)
    return unit_rms(x)
def roomtone(d):
    return unit_rms(hp(lp(noise(d), 1200), 60))
def tinkles(d, rate=1.2):
    out = np.zeros(int(d*SR))
    for i in range(int(d*rate)):
        s = bell(rng.uniform(2400, 4200), d=0.5, tau=0.12)*rng.uniform(0.3, 1)
        o = int(rng.uniform(0, max(0.01, d-0.5))*SR); m = min(len(s), len(out)-o); out[o:o+m] += s[:m]
    return unit_rms(out)
def clock(d):
    out = np.zeros(int(d*SR)); s = tick(2600, 0.03)
    for i in range(int(d)):
        o = int(i*SR); out[o:o+len(s)] += s*(1 if i % 2 else 0.7)
    return unit_rms(out)
def kitchen(d):
    return unit_rms(hp(lp(noise(d), 2500), 150)*0.5 + 0.0)
def birds(d):
    out = np.zeros(int(d*SR))
    for i in range(int(d*0.8)):
        dd = rng.uniform(0.08, 0.18); t = t_(dd); f0 = rng.uniform(2500, 4000)
        ph = 2*np.pi*np.cumsum(f0 + 900*np.sin(2*np.pi*rng.uniform(15, 30)*t))/SR
        s = np.sin(ph)*np.sin(np.pi*np.arange(len(t))/len(t))
        o = int(rng.uniform(0, d-dd)*SR); out[o:o+len(s)] += s*rng.uniform(0.3, 1)
    return unit_rms(out + 1e-4)
def seagulls(d):
    out = np.zeros(int(d*SR))
    for i in range(int(d*0.25)):
        dd = 0.35; t = t_(dd); f = 1400 - 500*t/dd
        ph = 2*np.pi*np.cumsum(f)/SR; s = (np.sin(ph) + 0.4*np.sin(2*ph))*np.sin(np.pi*t/dd)
        o = int(rng.uniform(0, d-dd)*SR); out[o:o+len(s)] += s
    return unit_rms(out + 1e-4)

# ---- music ----
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def hz(n, o): return 440*2**((NOTE[n] + 12*(o-4) - 9)/12)
def musicbox(dur, chords, bpm=96, octave=5):
    step = 60/bpm/2; out = np.zeros(int(dur*SR)+SR*2); i = 0; t = 0.0
    while t < dur:
        ch = chords[int(t // (step*8)) % len(chords)]
        pat = [0, 1, 2, 1, 0, 2, 1, 2]
        n = ch[pat[i % 8]]; f = hz(n[0], n[1] + octave - 5)
        s = bell(f, d=1.4, tau=0.45)*(0.9 if i % 4 == 0 else 0.6)
        o = int(t*SR); out[o:o+len(s)] += s
        if i % 8 == 0:
            r = bell(hz(ch[0][0], ch[0][1] + octave - 6), d=2.0, tau=0.9)*0.5; out[o:o+len(r)] += r
        i += 1; t += step
    return out[:int(dur*SR)]
def marimba(dur, chords, bpm=112):
    step = 60/bpm/2; out = np.zeros(int(dur*SR)+SR); i = 0; t = 0.0
    pat = [0, 2, 1, 2, 0, 2, 1, 0]
    while t < dur:
        ch = chords[int(t // (step*8)) % len(chords)]
        n = ch[pat[i % 8]]; f = hz(n[0], n[1]); d = 0.5; tt = t_(d)
        s = (np.sin(2*np.pi*f*tt) + 0.25*np.sin(2*np.pi*4*f*tt)*np.exp(-tt/0.03))*np.exp(-tt/0.16)
        s[:96] *= np.linspace(0, 1, 96); o = int(t*SR); out[o:o+len(s)] += s*(1 if i % 2 == 0 else 0.7)
        if i % 4 == 0:
            fb = hz(ch[0][0], ch[0][1]-2); tb = t_(0.6); b = np.sin(2*np.pi*fb*tb)*np.exp(-tb/0.25); b[:96] *= np.linspace(0, 1, 96)
            out[o:o+len(b)] += 0.8*b
        i += 1; t += step
    return out[:int(dur*SR)]
def epiano(dur, chords, bpm=78):
    bar = 60/bpm*4; out = np.zeros(int(dur*SR)+SR*4); t = 0.0; k = 0
    while t < dur:
        ch = chords[k % len(chords)]
        for j, (beat, vel) in enumerate([(0, 1), (1.5, 0.6), (2.5, 0.7)]):
            o = int((t + beat*60/bpm)*SR); d = 1.6; tt = t_(d)
            for n in ch:
                f = hz(n[0], n[1]); s = (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*2*f*tt)*np.exp(-tt/0.3))*np.exp(-tt/0.7)
                s *= 1 + 0.15*np.sin(2*np.pi*5*tt); s[:240] *= np.linspace(0, 1, 240)
                out[o:o+len(s)] += s*vel/len(ch)
        fb = hz(ch[0][0], ch[0][1]-1); tb = t_(bar); b = np.sin(2*np.pi*fb*tb)*np.exp(-tb/1.2); b[:480] *= np.linspace(0, 1, 480)
        o = int(t*SR); out[o:o+len(b)] += 0.5*b
        t += bar; k += 1
    return lp(out[:int(dur*SR)], 4500)

# ---- mixing helpers ----
def place(buf, s, at, gain):
    o = int(at*SR)
    if o >= len(buf): return
    m = min(len(s), len(buf)-o); buf[o:o+m] += s[:m]*gain
def speech_mask(n, regions, att=0.08, rel=0.3):
    m = np.zeros(n)
    for a, b in regions: m[int(a*SR):int(b*SR)] = 1
    # smooth: attack/release via one-pole on 1 ms blocks
    blk = 48; nb = (n + blk - 1)//blk; mb = np.array([m[i*blk:(i+1)*blk].max() if i*blk < n else 0 for i in range(nb)])
    out = np.zeros(nb); y = 0; ca = np.exp(-1/(att*1000)); cr = np.exp(-1/(rel*1000))
    for i in range(nb):
        x = mb[i]; c = ca if x > y else cr; y = c*y + (1-c)*x; out[i] = y
    return np.repeat(out, blk)[:n]
def floors(x, sr=SR, dur=None):
    w = int(0.05*sr); res = []
    for b in range(6):
        seg = x[b*10*sr:(b+1)*10*sr]; n = len(seg)//w
        r = np.sqrt(np.mean(seg[:n*w].reshape(n, w)**2, axis=1) + 1e-12)
        res.append(round(20*np.log10(np.percentile(r, 10)), 1))
    return res
def read(p):
    sr, x = wavfile.read(p); x = x.astype(np.float64)
    if x.ndim > 1: x = x.mean(axis=1)
    return x/32768.0
def write(p, x):
    wavfile.write(p, SR, (np.clip(x, -1, 1)*32767).astype(np.int16))
def whale(d=2.2, f0=260):
    t = t_(d); f = f0*(1 + 0.45*np.sin(np.pi*t/d)) + 8*np.sin(2*np.pi*5*t)
    ph = 2*np.pi*np.cumsum(f)/SR; x = np.sin(ph) + 0.3*np.sin(2*ph)
    return norm(lp(x, 1200)*np.sin(np.pi*t/d)**1.2)
def clap(d=0.2):
    return norm(bp(noise(d), 800, 5000)*env_exp(d, 0.03, 0.001))
