# FactToons editing toolkit (code only, never videos)

Captions, speech bubbles, graphics and sound design for the daily FactToons videos.
Used by the "Daily fact videos" scheduled task. Get it in a run with:

    git clone --depth 1 -b toolkit https://github.com/Lurodis/facttoons-media /tmp/ftw/ed
    mkdir -p /tmp/ftw/ft     # tts.json goes here

Every path in the scripts assumes `/tmp/ftw/ed` (this code) and `/tmp/ftw/ft/tts.json`.
Needs: `pip install --break-system-packages noisereduce` (Path A only); Playwright,
numpy, scipy, PIL and ffmpeg are already in the sandbox.

## Files

| file | what it does |
|---|---|
| `parse_tts.py` | Turns saved ElevenLabs results (with timestamps) into `tts.json`: `{index: {url, dur, words: [[word, start, end]]}}`, times relative to the line. Keys: video 1 = 0-5, video 2 = 10-15, video 3 = 20-25. Video time = (k-1)*10 + 0.5 + start. |
| `core.py` | Builds the transparent 1080x1920 overlay page. `beat_words(base, merges)` (spoken numbers -> digits), `chunks(...)` (caption groups), `build_html(path, data, font_css, css, defs, gfx_js)`. The page exposes a pure `render(t)`. |
| `render.py` | Path A. `test` = contact sheet over the real video with TikTok safe-zone guides; `full` = renders the overlay at 24 fps and composites it onto the local video with the mixed audio. |
| `sfx.py` | Synthesized sounds: one-shots, ambiences, music beds (musicbox, marimba, epiano), plus `place`, `speech_mask`, `floors`. |
| `mix.py` | Path A audio: denoise hissy beats, add bed/ambience/effects, two-pass loudnorm to -14 LUFS, checks (ebur128, floors, spectrogram). |
| `stem.py` | Path B audio: the bed + ambience + effects as one stem WAV for an extra compose track. |
| `matte.py` | Path B video: overlay -> two "matte" videos for fal's blend-video, plus `sheet` for placement checks over still frames. |
| `examples/` | 4 Dec 2026 videos: `v1.py`..`v3.py` overlays (snowflakes, sound underwater, brain energy), `v1a.py`..`v3a.py` Path A mixes, `v1_stem.py` Path B stem. |

## Path A (the run can download from fal storage)

Download the final video (`curl -sSfL -o v1.mp4 <download link>`), then
`ffmpeg -i v1.mp4 -vn -ac 1 -ar 48000 v1_orig.wav`, write `v1.py` and `v1a.py`, and:

    python3 v1.py                                   # writes v1.html
    python3 /tmp/ftw/ed/render.py test v1.html v1.mp4 1,5,12,25,35,48,58 t1.jpg
    python3 v1a.py                                  # writes v1_mix.wav, prints checks
    python3 /tmp/ftw/ed/render.py full v1.html v1.mp4 v1_mix.wav out_v1.mp4 60.0

About 90-100 s per full render on 2 CPUs.

## Path B (fal storage is blocked: everything stays on fal)

Tested 4 Dec 2026. `fal-ai/workflow-utilities/blend-video` blends plane by plane in YUV,
so a normal alpha composite is done in two passes with specially built matte videos:

1. Sound: measure a narration MP3 with `fal-ai/ffmpeg-api/loudnorm` (print_summary),
   build the stem with `stem.py`, host it, and add it to the STEP 6 compose as track
   `fx` (one keyframe at 0, duration = stem length <= 60000). Then STEP 6B as usual.
2. Read the 6B video's width, height and duration with `fal-ai/ffmpeg-api/metadata`.
3. `python3 /tmp/ftw/ed/matte.py build v1.html <duration+0.5> v1 <W> <H>` -> `v1_mask.mp4`, `v1_prem.mp4`.
4. Host both (temporary media branch), then:
   - blend-video: bottom = 6B video, top = mask, `blend_mode "multiply"`, opacity 1, shortest true
   - blend-video: bottom = that result, top = prem, `blend_mode "addition"`, opacity 1, shortest true
5. blend-video drops the audio: re-add it with `fal-ai/ffmpeg-api/compose` (video track =
   the blended video, one keyframe; one audio track = the 6B compressor WAV).
6. Check: metadata (duration, 44.1/48 kHz audio), loudnorm summary, whisper sync, frames via
   `extract-nth-frame` + `inspect_images`. Then `trim-video` for the iPhone download copy.

For placement checks before any of that, `inspect_images` saves PNG previews of fal
frames locally; `matte.py sheet v1.html 5,12,... a.png,b.png,... sheet.jpg`.

## Gotchas (learned the hard way)

- An SVG `filter` on a perfectly horizontal or vertical line (zero-height bounding box)
  makes it vanish. Use `filterUnits="userSpaceOnUse"` (see `glow2`) or draw a thin rect.
- JS: `-x ** 2` is a syntax error; use `Math.pow`.
- Put shared SVG gradients in one always-visible `<defs>`; gradients inside hidden
  elements don't render.
- Anton has no "×" glyph; use "X".
- Keep overlays out of TikTok's UI: top 192 px, bottom from 1536 px, right of 918 px.
- Fonts: wait for `document.fonts` before screenshots (both renderers do).
- Character lines: show a bubble only when the line is actually audible.
