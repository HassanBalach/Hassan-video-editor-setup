---
name: hassan-video-edit
description: Hassan's video editing workflow with two named styles — "Google Soft" (light Material motion graphics, white cards, video morphs into card / circle) and "Bold Cinema" (big stacked bold text, dynamic camera zooms and shakes, frosted-glass B-roll, cinematic SFX). Turns a raw talking-head phone video (Urdu / Hindi / English) into a cut, HD, captioned short with a natural pro voice and music, rendered with HyperFrames. Use whenever Hassan sends a video to edit, names one of the styles, or asks for a short / reel / new video project in this repo.
---

# Hassan's video edit — two styles

Repo layout: `scripts/` (shared pipeline), `shared/` (fonts, GSAP), `styles/<style>/` (STYLE.md rules +
`template/index.html`), `projects/<style>/<name>/` (every edited video, sorted by style), `work/<name>/` (ignored).

| name | look | reference | template |
| --- | --- | --- | --- |
| **Google Soft** | light canvas, Google colours, white pills/cards, video morphs (card / circle), soft pops | `projects/google-soft/` | `styles/google-soft/` |
| **Bold Cinema** | face full-screen, huge stacked bold text, punch-in zooms / shakes / flashes, dark glass B-roll, boom/riser SFX | `projects/bold-cinema/` | `styles/bold-cinema/` |

**Always ask Hassan which style before editing** (unless he already named it in his message), e.g.
"Which style for this one — Google Soft or Bold Cinema?". Then read that style's reference file:
`styles/google-soft/STYLE.md` (+ `style-guide.md`, `scene-patterns.md` there) or `styles/bold-cinema/STYLE.md`. Both styles share everything else
below (cutting, captions rules, natural pro voice, music, delivery).

Talk to Hassan in plain English (he may write in Hindi / Urdu / Roman Urdu — answer in English unless he asks
otherwise). He is a creator, not a video engineer: explain choices in one line each, never dump tool output.

## The edit, step by step

0. **Setup (once per container):** `./setup.sh` — Whisper (sherpa-onnx, from GitHub releases because
   HuggingFace is blocked in cloud sessions), RNNoise, HyperFrames CLI, headless Chrome.
1. **Ask the style** (Google Soft or Bold Cinema) — you can start step 2 while waiting for the answer.
2. **Start the project:** `scripts/new.sh <raw.mp4> <name>` → creates `work/<name>/` and runs
   `transcribe.py` (silence-split chunks + English transcript, loudness per chunk).
3. **Pick what to drop** from `work/<name>/chunks.json`:
   - chunks below about -28 dB (mumbling, not talking to camera), `[static]` / `[Noise]`, anything under 0.4 s with no words
   - **repeated takes:** when a sentence is said twice, keep the complete/cleaner one and drop the false start
   - never drop real content just to shorten; the short version is a separate cut.
4. **Cut:** `python3 scripts/cut.py <raw.mp4> work/<name> --drop 0,1,15` → every pause trimmed to ~0.12 s each
   side, 1080×1920 30 fps → `work/<name>/edited_HD.mp4`. Verify a few windows by re-transcribing.
5. **Stage:** `scripts/stage.sh work/<name> <style> <name>` → `projects/<style>/<name>/` (that style's template,
   shared fonts + GSAP, footage with dense keyframes). Below, `P` = `projects/<style>/<name>`.
6. **Captions:** write `P/captions.json` (chunk id → clean English caption, `[keywords]` in
   brackets get the accent colours) and `hide.json` for windows where a hero / stack / B-roll title says the
   same line, then `python3 scripts/captions.py work/<name> P`. It prints each chunk's time on
   the **edited** timeline — every animation time comes from that table.
   - Only caption what was actually said. If a phrase is unclear, leave it uncaptioned rather than guess.
   - Numbers on screen must match the audio exactly; if ambiguous, re-run ASR in several modes, then ask.
7. **Scenes** in `P/public/index.html`, following the chosen style's reference file.
8. **SFX cues** in `P/sfx_events.json` — one cue per visual event (`scripts/sfx.py` lists the sounds).
9. **QA before the long render:** `npx hyperframes lint P/public` (0 errors) and
   `npx hyperframes snapshot P/public --no-end --at <one time per scene>`; read the contact sheets
   and fix anything on the face, overlapping, clipped or unreadable.
10. **Natural pro voice — mandatory, both styles, every video (Hassan's rule):** `python3 scripts/voice.py work/<name>/raw.mp4 work/<name>` (preset
    `natural`: NO noise reduction, only EQ + harmonic exciter + gentle compression → `voice_pro.wav`). Hassan
    rejected denoised voices — RNNoise / FFT denoise made his voice cut out and sound garbled; his room is quiet.
    `mix.sh` creates it automatically if it's missing and never falls back to the `edited_HD.mp4` audio.
11. **Render + mix:** `scripts/render.sh work/<name> P` (run with the Bash tool's background mode;
    ~13 s per second of video) → `final_with_music.mp4` + `final_no_music.mp4`. To change only audio later:
    `scripts/mix.sh work/<name> P` (no re-render).
12. **Deliver:** send both files, list what's in each section with timestamps and the choices you made, and
    commit the project's source (not mp4/wav) back to the repo.

## Audio-only projects (voice-over → full motion-graphics video)

Reference: `projects/bold-cinema/cyberbullying` (16:9, 2:26, no footage). When Hassan sends only audio:
- `scripts/new.sh <audio.m4a> <name>` works as is (ffmpeg reads the audio; it's saved as `raw.mp4`).
- Don't cut a scripted narration — keep its pacing: write `work/<name>/segments.json` = `[[0, <duration>]]`,
  then `python3 scripts/voice.py ...` (pro voice) and `captions.py` work unchanged. No `cut.py` / `stage.sh`.
- Make the project by hand: `projects/<style>/<name>/public/` with `shared/fonts` + `shared/vendor` copied in,
  your own `index.html` (no `<video>`; the whole frame is motion graphics), `captions.json`, `hide.json`.
- Ask the format (16:9 or 9:16). For 16:9 add an empty `projects/<style>/<name>/wide` file → captions.py
  uses up to 6 words / 34 chars per caption.
- Serious topics: put `serious` in `projects/<style>/<name>/music_mood` (slow, minor key, no drums).
- Stock footage sites are blocked from cloud sessions — build every scene as animation (phones, chats,
  networks, checklists, step timelines, big kinetic text); ask Hassan for his own clips if he wants real footage.
- Render time for 16:9 is about the same per second as 9:16 (~13 s per second of video).

## Downloading reference videos (yt-dlp)

`./setup.sh` installs yt-dlp. Use it when Hassan sends a reel / short / video link to study (style, hook, pacing):

```bash
mkdir -p work/refs
yt-dlp --js-runtimes node -o "work/refs/%(extractor)s_%(id)s.%(ext)s" -f "bv*+ba/b" --merge-output-format mp4 "<url>"
```

- Works for YouTube, Instagram, TikTok, Facebook links. `work/` is ignored, so references are never committed.
- Then study it: `ffmpeg -ss <t> -i <file> -frames:v 1 shot.jpg` for stills, or run `scripts/transcribe.py` for the words.
- Cloud sessions block these sites by default. If yt-dlp fails with `403 Forbidden (agent proxy ...)`, the
  hosts must be allowed in the environment's network settings (youtube.com, googlevideo.com, instagram.com,
  cdninstagram.com, fbcdn.net, facebook.com, tiktok.com, tiktokcdn.com and their subdomains).
- Private / login-only posts need cookies (`--cookies cookies.txt`); ask Hassan instead of guessing.
- Reference only: study and learn from these, don't re-upload other creators' videos.

## Shared rules

- B-roll: stock sites (Pexels, Pixabay, YouTube, Wikimedia, archive.org) are blocked from cloud sessions by default, so
  B-roll is animated in HyperFrames (style-specific look), or clips Hassan records / downloads himself, or
  Pexels via an allowed host + API key through the secure credential form.
- Short reels (< 60 s): one beat per sentence or two; the outro may overlap the last spoken line.

## Lessons from past edits

- Fresh container: run `./setup.sh` first (~5 min, 2 GB model) — check `models/` and `node_modules/` exist.
- Don't put a CSS `transform` (translateX(-50%), scaleX(0)) on anything GSAP animates — centre with
  `left:0; right:0; margin:0 auto; width:fit-content` and set start states in `fromTo`.
- ASR mishears "action" as "section" / "elections" and "walk" as "work", "habit" as "airbit" in Hassan's accent — check context.
- When Hassan talks without pauses, transcribe.py gives one long chunk (20+ s) and captions drift. Split it at short
  pauses (`silencedetect=n=-30dB:d=0.15` on that range) into ~3–6 s chunks in chunks.json before cut.py.
- **Short reels (< 60 s):** one section per sentence or two, one hero only, outro may overlap the last spoken
  line (its text should repeat that line, e.g. "Let me know in the comments").
- Ambiguous phrase (e.g. "if not then, when?"): caption what ASR consistently hears across modes and
  tell Hassan, so he can correct it.
- When waiting on a render, don't `pgrep -f render.sh` / `pkill -f` from a shell whose own command line
  contains that pattern — it matches itself. Check for the output file or use the background task notification.
- Start the render with the Bash tool's background mode, never `cmd &` inside a normal call — the render is
  cancelled (`render_cancelled_parent_exited`) when that shell exits.
- Render speed on 4 CPUs: ~13 s of wall time per second of video.

## Hard rules

- HyperFrames contract: one paused GSAP timeline at `window.__timelines["<composition-id>"]`; no
  `Math.random` / `Date.now` (seeded PRNG only); local fonts only; transforms/opacity over layout props;
  never tween visibility on `.clip` elements; `fromTo` with explicit start states.
- Music: no YouTube Audio Library or other external tracks are reachable from cloud sessions. Use
  `scripts/music.py` (original, no credit needed) and always also deliver the no-music version.
- Don't claim you listened to audio — you can only measure it (loudness, spectrum, re-transcription).
