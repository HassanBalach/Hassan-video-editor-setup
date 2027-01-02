---
name: hassan-video-edit
description: Hassan's video editing workflow with three named styles — "Simple Natural" (untouched face video, hook on top and captions in smaller Bold Cinema text, no boxes), "Google Soft" (light Material motion graphics, white cards, video morphs into card / circle) and "Bold Cinema" (big stacked bold text, dynamic camera zooms and shakes, frosted-glass B-roll, cinematic SFX). Turns a raw talking-head phone video (Urdu / Hindi / English) into a cut, HD, captioned short with a natural pro voice and music, rendered with HyperFrames. Use whenever Hassan sends a video to edit, names one of the styles, or asks for a short / reel / new video project in this repo.
---

# Hassan's video edit — three styles

Repo layout: `scripts/` (shared pipeline), `shared/` (fonts, GSAP), `styles/<style>/` (STYLE.md rules +
`template/index.html`), `projects/<style>/<name>/` (every edited video, sorted by style), `work/<name>/` (ignored).

| name | look | reference | template |
| --- | --- | --- | --- |
| **Google Soft** | light canvas, Google colours, white pills/cards, video morphs (card / circle), soft pops | `projects/google-soft/` | `styles/google-soft/` |
| **Bold Cinema** | face full-screen, huge stacked bold text, punch-in zooms / shakes / flashes, dark glass B-roll, boom/riser SFX | `projects/bold-cinema/` | `styles/bold-cinema/` |
| **Simple Natural** | face untouched, hook on top + captions below in smaller Bold Cinema text (no boxes), no effects | `projects/simple-natural/` | `styles/simple-natural/` |

**Always ask Hassan which style before editing** (unless he already named it in his message), e.g.
"Which style for this one — Google Soft, Bold Cinema or Simple Natural?". Then read that style's reference file:
`styles/google-soft/STYLE.md` (+ `style-guide.md`, `scene-patterns.md` there) `styles/bold-cinema/STYLE.md` or `styles/simple-natural/STYLE.md`. All styles share everything else
below (cutting, captions rules, natural pro voice, music, delivery).

Talk to Hassan in plain English (he may write in Hindi / Urdu / Roman Urdu — answer in English unless he asks
otherwise). He is a creator, not a video engineer: explain choices in one line each, never dump tool output.

## The edit, step by step

0. **Setup (once per container):** `./setup.sh` — Whisper (sherpa-onnx, from GitHub releases because
   HuggingFace is blocked in cloud sessions), RNNoise, HyperFrames CLI, headless Chrome.
1. **Ask the style** (Google Soft, Bold Cinema or Simple Natural) — you can start step 2 while waiting for the answer.
2. **Start the project:** `scripts/new.sh <raw.mp4> <name>` → creates `work/<name>/` and runs
   `transcribe.py` (silence-split chunks + English transcript, loudness per chunk).
3. **Pick what to drop** from `work/<name>/chunks.json`:
   - chunks below about -28 dB (mumbling, not talking to camera), `[static]` / `[Noise]`, anything under 0.4 s with no words
   - **repeated takes:** when a sentence is said twice, keep the complete/cleaner one and drop the false start
   - never drop real content just to shorten; the short version is a separate cut.
4. **Cut:** `python3 scripts/cut.py <raw.mp4> work/<name> --drop 0,1,15` → every pause trimmed to ~0.12 s each
   side, 1080×1920 30 fps → `work/<name>/edited_HD.mp4`. Verify a few windows by re-transcribing.
5. **Stage:** `scripts/stage.sh work/<name> <style> <name>` (style: google-soft | bold-cinema | simple-natural) → `projects/<style>/<name>/` (that style's template,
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
    ~13 s per second of video) → `final_with_music.mp4`. The no-music file is still made by the script, but it is **not delivered**. To change only audio later:
    `scripts/mix.sh work/<name> P` (no re-render).
12. **Deliver:** send **only the with-music file** (`final_with_music.mp4`, copied to the repo root as
    `<name>_with_music.mp4`). Never send or offer the no-music version unless Hassan asks for it by name.
    List the sections with timestamps and the choices you made, and commit the project's source (not mp4/wav).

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

## Green screen + long form (16:9)

Reference: `projects/bold-cinema/school-long` (its `build/` folder has the scripts used; they contain
per-session paths, so copy and adjust them).
- Key with `scripts/greenscreen.py` (needs `models/rvm.onnx`, RobustVideoMatting v1.0.0 mobilenetv3 fp32 from its
  GitHub releases). FFmpeg's `chromakey` eats his grey hoodie. `--left 50` masks the wall beside the cloth.
- Backgrounds: `shared/backgrounds/mschool-{studio,classroom,brand}` (HTML + PNG). Hassan chose **Studio**. The
  sign is plain text until he sends the MSchool logo.
- Shift him ~250 px right, put text stacks on the left under the sign, and zoom from the left edge
  (`transformOrigin 0 170px`, max ~1.16) so the sign stays in frame.
- When he says "like this school" and leaves a gap, insert the second clip there **with its own sound**, mute our
  music under it, and end on a full sentence. Reuse other shots from it as silent B-roll that matches the words.
- `cut.py` / `stage.sh` are for vertical video; for 16:9 cut per segment (also avoids running out of memory).
- **Vertical version of a 16:9 edit** (`projects/bold-cinema/school-long-vertical`): don't crop the finished video.
  Top panel (0–760 px) holds the sign + text stacks and B-roll titles; a 1080×1160 window below holds Hassan or the
  footage, cropped per shot around its subject. Captions at y 1530. Same map.js, voice, music and SFX timing. Put a
  hook stack in the panel from 0.0 s.
- Leave other schools' phone numbers / contact screens out of MSchool videos.

### Every thought must be complete (Hassan's feedback on the 2027 long video)
His words: it shows that clips were stuck together; some ideas don't attach to the next one. Clean audio cuts are not enough.
- **Cut by idea, not by line.** Before cutting, write each idea as: setup -> point -> result. Keep all of it or remove all of it.
- **Never end a part on an open problem.** Part 7 stopped at "now I must earn for my wife and children" because the answer
  (16:01-16:29, "I'll work hard and try before graduation, people will say be like us") was dropped together with a sensitive bit.
  If a sensitive bit sits in the middle, remove only that bit and keep the conclusion.
- **Check the first words after every jump.** "It's not like that", "so", "if someone heard it", "that thing" need the sentence before them.
  Part 5 jumped from "today I understand" to "if someone heard one thing" without the advice idea in between (9:11-9:31).
- **Read the kept text only, top to bottom**, without the removed lines, before keying. Every join must make sense to a stranger.
  Then list the joins that jump over more than ~5 s and show Hassan those joins when he approves the script.
- **If a jump can't be avoided, bridge it on purpose:** a short title card, a new place, or ask him to record one linking sentence.
- **Joined video:** parts need a small breath (about 0.4-0.6 s) and a clear chapter change between topics, not a hard jump.
- After the render, listen across every join in the *full* video for meaning, not only for clipped words.

## Shared rules

- B-roll: stock sites (Pexels, Pixabay, YouTube, Wikimedia, archive.org) are blocked from cloud sessions, so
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
  `scripts/music.py` (original, no credit needed). Deliver the **with-music** version only.
- Don't claim you listened to audio — you can only measure it (loudness, spectrum, re-transcription).
