"""Path B: the sound-design stem (music bed + ambience + one-shot effects) for a video
whose narration and clip audio live on fal and can't be downloaded.

The stem is added as ONE extra audio track (id "fx", one keyframe at 0 ms, duration =
stem length, never longer than 60000 ms) in the STEP 6 compose. compose scales every
track by the same factor, so levels are authored relative to the narration's own level:
measure one or two narration MP3s with fal-ai/ffmpeg-api/loudnorm (print_summary true)
and pass input_integrated as narr_lufs and input_true_peak as narr_peak.

The 6B compressor squeezes the narration (above its -36 dB threshold) but only lifts
the quiet bed, so the bed comes out about 3-5 dB louder relative to the narration than
authored. The defaults already allow for that (music -18, ambience -24, effects -4 dB
extra) versus the Path A levels (-14 / -20 / 0).

Speech regions for ducking come from tts.json (narration) plus the character lines you
pass (absolute seconds). Effects are muted over character lines.
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfx import *
from mix import narration_regions


def build_stem(base, char_lines, events, amb_plan, music, out, narr_lufs, narr_peak,
               dur=60.0, music_db=-18, amb_db=-24, fx_extra=-4, cleaned=()):
    """base: tts.json index of the video's first line (0, 10 or 20).
    events: [(time_s, sound_array, gain_db_below_narration_peak)], as in Path A.
    amb_plan: {beat: (fn(duration)->array, rel_db) or (None, 0)}.
    cleaned: beats whose clip audio is known to be hissy; they get no noise-based ambience."""
    n = int(round(dur * SR))
    ref = db(narr_lufs)
    pk = db(narr_peak)
    speech = narration_regions(base) + list(char_lines)
    m = music[:n] if len(music) >= n else np.pad(music, (0, n - len(music)))
    m = m / (np.sqrt(np.mean(m ** 2)) + 1e-12) * ref * db(music_db)
    m *= (1 - (1 - db(-7)) * speech_mask(n, speech))
    fi, fo = int(1.5 * SR), int(2.0 * SR)
    m[:fi] *= np.linspace(0, 1, fi); m[-fo:] *= np.linspace(1, 0, fo)
    amb = np.zeros(n); xf = int(0.3 * SR)
    for k, (fn, rel) in amb_plan.items():
        if fn is None:
            continue
        a = int((k - 1) * 10 * SR); b = n if k == 6 else int(k * 10 * SR)
        a0 = max(0, a - xf)
        seg = unit_rms(fn((b - a0) / SR)[:b - a0]) * ref * db(amb_db + rel)
        w = np.ones(len(seg)); w[:xf] = np.linspace(0, 1, xf)
        if k < 6:
            w[-xf:] = np.linspace(1, 0, xf)
        amb[a0:b] += seg * w
    fx = np.zeros(n)
    for at, s, g in events:
        place(fx, s, at, pk * db(-g + fx_extra))
    if char_lines:
        fx *= (1 - speech_mask(n, [(a - 0.06, b + 0.04) for a, b in char_lines], att=0.02, rel=0.04))
    stem = m + amb + fx
    top = np.abs(stem).max()
    if top > db(-1):
        stem *= db(-1) / top
    stem[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    write(out, stem)
    r = lambda x: round(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12), 1)
    print(f'stem {out}: {dur:.2f} s, peak {20*np.log10(np.abs(stem).max()+1e-12):.1f} dBFS, '
          f'music {r(m)} amb {r(amb)} fx {r(fx)} dBFS RMS (narration ref {narr_lufs} LUFS)')
    return out
