---
name: google-style-video-edit
description: Hassan's video editing style. Turns a raw talking-head phone video (Urdu / Hindi / English) into a clean, HD, Google-style animated short — silences and repeated takes cut, voice denoised, captions, soft Material motion graphics (video morphs into card / circle, search bars, chat bubbles, count-up bars, check + confetti), SFX and an original music bed — rendered with HyperFrames. Use whenever Hassan sends a video to edit, asks for "my style", "Google style", a short / reel, or a new video project in this repo.
---

# Google-style video edit (Hassan's style)

The pipeline scripts live in this repo (`scripts/`), the reusable composition in `template/`, and a
complete worked example in `examples/fsc-after-what-next/`. Read `references/style-guide.md` before designing
scenes and `references/scene-patterns.md` when you build them.

Talk to Hassan in plain English (he may write in Hindi / Urdu / Roman Urdu — answer in English unless he asks
otherwise). He is a creator, not a video engineer: explain choices in one line each, never dump tool output.

## The edit, step by step

0. **Setup (once per container):** `./setup.sh` — Whisper (sherpa-onnx, from GitHub releases because
   HuggingFace is blocked in cloud sessions), RNNoise, HyperFrames CLI, headless Chrome.
1. **Start the project:** `scripts/new.sh <raw.mp4> <name>` → creates `work/<name>/` and runs
   `transcribe.py` (silence-split chunks + English transcript, loudness per chunk).
2. **Pick what to drop** from `work/<name>/chunks.json`:
   - chunks below about -28 dB (mumbling, not talking to camera), `[static]` / `[Noise]`, anything under 0.4 s with no words
   - **repeated takes:** when a sentence is said twice, keep the complete/cleaner one and drop the false start
     (e.g. "If you are…" followed by "If you are a coder…" → drop the first)
   - never drop real content just to shorten; the short version is a separate cut.
3. **Cut:** `python3 scripts/cut.py <raw.mp4> work/<name> --drop 0,1,15` → denoised voice at -14 LUFS, every
   pause trimmed to ~0.12 s each side, 1080×1920 30 fps → `work/<name>/edited_HD.mp4`.
   Verify: re-transcribe a few windows of the output and check no word is clipped.
4. **Stage:** `scripts/stage.sh work/<name> projects/<name>` (template + footage with dense keyframes).
5. **Captions:** write `projects/<name>/captions.json` (chunk id → clean English caption, `[keywords]` in
   brackets get the brand colours) and `hide.json` for full-screen hero windows, then
   `python3 scripts/captions.py work/<name> projects/<name>`. It prints each chunk's time on the **edited**
   timeline — every animation time comes from that table.
   - Only caption what was actually said. If a phrase is unclear, leave it uncaptioned rather than guess.
   - Numbers on screen must match the audio exactly. If a number is ambiguous, re-run ASR on that window in
     several modes and, if still unsure, ask Hassan.
6. **Storyboard → scenes** in `projects/<name>/public/index.html` (see "Storyboarding" below).
7. **SFX cues** in `projects/<name>/sfx_events.json` — one cue per visual event (see style guide).
8. **QA before the long render:** `npx hyperframes lint projects/<name>/public` (0 errors) and
   `npx hyperframes snapshot projects/<name>/public --no-end --at <one time per scene>`; read the contact sheets
   and fix anything on the face, overlapping, clipped or unreadable. Zoom (`--zoom x,y,w,h`) on any Urdu/Arabic text.
8b. **Pro voice:** `python3 scripts/voice.py work/<name>/raw.mp4 work/<name>` (default `--preset natural`: NO noise reduction,
    only EQ + harmonic exciter + gentle compression. Hassan rejected the denoised warm/bright presets — RNNoise
    and FFT denoise made his voice cut out and sound garbled. His room is quiet (~-55 dB floor), so don't denoise) → `voice_pro.wav`. Hassan wants this on every video. `scripts/mix.sh` uses it
    automatically; to change only the audio of a finished video, rerun `scripts/mix.sh` (no re-render).
9. **Render + mix:** `scripts/render.sh work/<name> projects/<name>` (~25 min per 2.5 min of video on 4 CPUs;
   run in the background, tell Hassan the estimate) → `final_with_music.mp4` + `final_no_music.mp4`.
10. **Deliver:** send both files, list what's in each section with timestamps, list the choices you made,
    and commit the project's source (not the mp4/wav files) back to the repo.

## Storyboarding

- One **section** per idea in the talk (hook → problem → advice → proof → payoff → outro). Pacing: something
  on screen changes every 2–4 s, a new layout every 10–20 s, and a full-screen hero card only at the 2–3 biggest
  lines (the "mantras"). Never more than one hero per ~30 s.
- Each section picks one **video mode**: `full` (face full-bleed, graphics in the lower band / sides),
  `card` (video morphs into a rounded top card, graphic panel below), `pip` (video becomes a circle with a
  spinning colour ring, content fills the canvas). Morph between modes, never cut.
- Build visuals from what the speaker *means*, not literal words: questions → search bar + suggestions;
  "AI understands your language" → chat bubbles → prompt → app assembling; a percentage → count-up bars;
  "yes" → drawn check + confetti; comparison → flip cards; list of skills → hub diagram.
- Keep the face visible except during hero cards. Overlays live in safe zones (see style guide).
- End with the outro card: four dots → the main mantra → one-line takeaway → "Follow for more".

## Text style: "Bold Stack" (Hassan's current choice — use it by default)

Hassan rejected the Google-colour text, the four-dot rows and the small white boxes/pills ("awkward, not
professional"). Since reel-5 the default text design is **Bold Stack** (reference: `projects/reel-5`):
- Font: League Spartan 900/800 (`template/public/fonts/LeagueSpartan-*.woff2`), UPPERCASE, line-height 0.88.
- **Stacks** at the key lines: 2–4 lines of different sizes (100–300 px) centred over the chest (top ~900,
  never over the face), colours white / yellow #ffe11a / orange #ff9f1c / sky #5bc8f5 / hot red #ff5a36 for
  fear/fail words. Each line slams in (y 70, scale 1.3, blur 12 → 0, 0.32 s expo.out) on the spoken word;
  the camera punches in to 1.07 while a stack is up, and a soft dark gradient fades in over the lower half.
- **Captions**: 66 px League Spartan 800 uppercase white, keyword in yellow/sky/orange, text shadow only —
  **no box behind**. Hide captions (hide.json) while a stack shows the same line.
- No pills, no cards with white backgrounds, no Google dots/rings. Face stays full-screen; one small
  progress badge (e.g. "DAY 01 / 30") is fine.
- Ask before mixing in older Google-style scenes or B-roll.

## Dynamic camera + cinematic B-roll (Hassan's request from reel-5 — default from now on)

The face must never sit still. Reference: `projects/reel-5/public/index.html` (helpers `snap`, `move`, `drift`,
`setCam`, `shake`, `flash`, `tint`, `broll`). Structure: `#cam` (shake only) > `#video-wrap` (zoom/x only),
transformOrigin on the face (~540px 620px).
- Hook starts tight (1.3) and pulls back in 0.7 s; every line has a slow `drift` push (+4–8 %).
- `snap` punch-ins (0.14 s) on each stack line / strong word, steps 1.08 → 1.16 → 1.26 (max ~1.28, the
  478 px source gets soft beyond that); alternate x ±30–40 px on back-and-forth lines.
- `shake` + red `tint` on fear / fail words; `flash` (white) on big reveals; vignette + slow push + heartbeat
  on tense lines. Reset the camera (`setCam`) while a B-roll covers the screen.
- B-roll must feel like part of the shot (Hassan: plain slide-ins look like a separate video). `.br` is frosted
  glass (semi-transparent dark radial + `backdrop-filter: blur(26px)`) so the live video keeps moving behind;
  enter with a zoom-through (`#cam` scale 1.35 + blur, B-roll scales 1.3 → 1), exit by shrinking the glass
  (1 → 0.82, fade) while `#cam` pulls back to 1 and sharpens. Sounds: `zoom_in` + soft `hit` in, `whoosh` out.
  1.3–3 s each, one per ~10 s; bold Spartan titles; simple shapes (buildings, charts, cards swiped away,
  calendars). Hide captions while a B-roll title says the same line.
- SFX matched to meaning (sfx.py): `boom` on the biggest reveals, `riser` /
  `suck` before them, `heartbeat` for tension, `buzz` for fail, `glitch` for "people say", `coin` for
  money/client, `shutter` for documenting / REC, `zoom_in` on punch-ins, `pop`/`hit` on stack lines.
- GSAP gotcha: `fromTo` renders its start state at time 0 — use `immediateRender: false` for overlays that
  start visible (flash) and hide off-screen blurred layers with opacity 0 (blur bleeds onto the frame edge).

## B-roll (cutaways)

Hassan wants B-roll in his edits. Stock sites (Pexels, Pixabay, YouTube, Wikimedia, archive.org) are blocked
from cloud sessions, so offer: **A** animated B-roll built in HyperFrames (default), **B** clips he records or
downloads himself, **C** allow Pexels for the environment + a Pexels API key via the secure credential form.

Animated B-roll rules (see `projects/reel-3` for five working examples: maze, road of people, stairs climb,
start button + cursor, ? → ✓ rows):
- a full-screen `.broll` layer (paper background + dot grid) that slides up over the video
  (`broll(sel, tin, tout)`: `yPercent 100 → 0 → -100`, 0.5 s `power3.inOut`); voice and captions keep going
- 2–4 s each, roughly a third of the runtime at most, placed on lines where *showing* beats your face
  (metaphors, "everyone…", "take action", lists); keep the face on personal / emotional lines and the CTA
- each B-roll has a kicker + title at the top (y 160–300) and one visual metaphor in y 400–1500
- change the video mode (card / pip / full) with `tl.set` while a B-roll or hero covers the screen
- generic UI only: no real logos; a chat-app look is fine but no WhatsApp/brand logo

## Lessons from past edits

- Fresh container: run `./setup.sh` first (~5 min, 2 GB model) — check `models/` and `node_modules/` exist.
- Flex pills put a `gap` between every text node and span; wrap mixed text in one `<span>`.
- Don't put a CSS `transform` (translateX(-50%), scaleX(0)) on anything GSAP animates — centre with
  `left:0; right:0; margin:0 auto; width:fit-content` and set start states in `fromTo`.
- ASR mishears "action" as "section" / "elections" and "walk" as "work", "habit" as "airbit" in Hassan's accent — check context.
- When Hassan talks without pauses, transcribe.py gives one long chunk (20+ s) and captions drift. Split it at short
  pauses (`silencedetect=n=-30dB:d=0.15` on that range) into ~3–6 s chunks in chunks.json before cut.py.
- Dominoes / falling objects: rotate around the bottom corner only until they touch the next one (~24°), last one ~80°.
- Pills over the pip circle: put them at y 580 (under the circle), never at the top (y 160) in pip mode.

- **Short reels (< 60 s):** one section per sentence or two, one hero only, outro may overlap the last spoken
  line (its text should repeat that line, e.g. "Let me know in the comments").
- An SVG path with a round linecap shows a dot before `drawPath` starts — keep it `opacity: 0` until the draw.
- The template already animates the background blobs; don't add a second blob tween in the scenes block.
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
- No Google logo, wordmark or product names — "Google style" means the palette, the Material motion and
  the clean UI shapes only.
- Don't claim you listened to audio — you can only measure it (loudness, spectrum, re-transcription).
