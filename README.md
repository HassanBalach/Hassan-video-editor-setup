# Hassan Video Editor Setup

Turn a raw talking-head phone video (Urdu / Hindi / English) into a clean, HD, animated short:
silences and false starts cut, voice denoised, captions, Google-style motion graphics made with
[HyperFrames](https://github.com/heygen-com/hyperframes), sound effects and an original music bed.

## Folder layout

```
scripts/                 shared pipeline (transcribe, cut, voice, captions, sfx, music, stage, render, mix)
shared/                  fonts + GSAP used by both styles
styles/
  google-soft/           STYLE.md, style-guide.md, scene-patterns.md, template/index.html
  bold-cinema/           STYLE.md, template/index.html
  simple-natural/        STYLE.md, template/index.html
projects/
  google-soft/           fsc-after-what-next, reel-2, reel-3, reel-4
  bold-cinema/           reel-5, cyberbullying
  simple-natural/        reel-6
work/                    per-video scratch files (not committed)
```

## Edit styles

A third style, **Simple Natural** (`styles/simple-natural/`, first used for reel-6): your video untouched, a hook at
the top and captions at the bottom in smaller Bold Cinema text (no boxes), no effects — just cuts + pro voice.

The two fuller styles:

| | **Google Soft** | **Bold Cinema** |
| --- | --- | --- |
| used for | reels 1–4 | reel 5 onwards |
| background | light paper canvas, soft colour blobs | your video, full-screen, all the time |
| text | Outfit font, Google colours, white pills and cards | huge stacked UPPERCASE League Spartan, white / yellow / orange / sky, no boxes |
| captions | dark text in a white pill | bold white uppercase, coloured keyword, shadow only |
| video | morphs into a rounded card or a circle with a colour ring | stays full-screen; punch-in zooms, slow pushes, shakes, flashes |
| B-roll | light paper scenes that slide up | dark frosted glass with zoom-through in / zoom-out reveal, live video blurred behind |
| sound effects | soft pops, dings, swooshes | boom, riser, heartbeat, fail buzz, glitch, coin, shutter, zoom whoosh |
| feel | calm, clean, explainer | high-energy, cinematic, attention-grabbing |
| rules + template | `styles/google-soft/` | `styles/bold-cinema/` |
| videos | `projects/google-soft/` | `projects/bold-cinema/` |

Both use the same cutting, captions rules and music, and **both always get the pro voice** (`scripts/voice.py`,
natural preset: EQ + exciter + gentle compression, no noise reduction — `mix.sh` applies it automatically).
Say the style's name when you send a video ("edit this in Bold Cinema").

**Claude skill:** `.claude/skills/hassan-video-edit/` holds the workflow; each style's rules live in `styles/<style>/STYLE.md`. Any Claude Code session opened on this repo picks it up — just send the raw video and say
"edit this in my style".

**New video:** `scripts/new.sh raw.mp4 my-video` creates `work/my-video/` + `projects/my-video/` and transcribes.

## Pipeline

| step | command | what it does |
| ---- | ------- | ------------ |
| 0 | `./setup.sh` | installs sherpa-onnx + offline Whisper medium, RNNoise model, HyperFrames CLI + headless Chrome |
| 1 | `scripts/new.sh raw.mp4 myvid` (runs `transcribe.py`) | splits at silences, transcribes each chunk → `work/myvid/chunks.json` (id, start, end, loudness, text) |
| 2 | `python3 scripts/cut.py raw.mp4 work/myvid --drop 0,1,15` | drops the chunk ids you list (noise, mumbles, false starts, repeated takes), denoises, cuts every pause, upscales to 1080×1920 → `edited_HD.mp4` |
| 3 | `scripts/stage.sh work/myvid bold-cinema myvid` | creates `projects/<style>/myvid/` from that style's template (`google-soft` or `bold-cinema`), footage staged with dense keyframes |
| 4 | write `projects/<style>/myvid/captions.json` (+ optional `hide.json`), then `python3 scripts/captions.py work/myvid projects/<style>/myvid` | timed caption groups → `public/captions.js`; also prints every chunk's time on the edited timeline |
| 4b | `python3 scripts/voice.py work/myvid/raw.mp4 work/myvid` | natural pro voice (EQ + exciter + gentle compression, no noise reduction) → `voice_pro.wav`, used by the mix |
| 5 | design scenes in `projects/<style>/myvid/public/index.html` and cues in `sfx_events.json` | the creative part — see below |
| 6 | `npx hyperframes snapshot projects/<style>/myvid/public --at 5,20,40` | check frames before the long render |
| 7 | `scripts/render.sh work/myvid projects/<style>/myvid` | lint, render (~25 min for 2.5 min of video on 4 CPUs), mix voice + ducked music + SFX → `final_with_music.mp4`, `final_no_music.mp4` |

### Choosing chunks to drop (step 2)

Look at `chunks.json`: drop chunks that are very quiet (`db` below about -28, i.e. not talking to camera),
pure noise (`[static]`, `[Noise]`), and the weaker take whenever a sentence is said twice
(keep the complete one, drop the false start).

### captions.json

Keys are chunk ids, values are the caption text for that chunk; wrap keywords in brackets to colour them:

```json
{ "7": "[What] [should] [I] [study]? What shouldn't I?", "8": "Should I go to [university] or not?" }
```

`hide.json` lists `[start, end]` windows (edited timeline) where a full-screen title card owns the screen and captions should hide.

### Scene building blocks (styles/google-soft/template/index.html)

- **Video modes:** `mode("full" | "card" | "pip", t, duration)` morphs the footage between full screen, a rounded top card, and a circle; `chrome("#card-shadow" | "#pip-ring", t0, t1)` fades the frame/ring in and out.
- **Helpers:** `layer`, `popIn`, `drawPath`, `typeText`, `blink`.
- **Look:** Material-style easing (`expo.out`, `power3.inOut`, `back.out(1.7)`), the four brand colours (`--blue --red --yellow --green`), soft blurred blobs behind the video.
- **Patterns in the example:**
  - search bar with suggestions
  - circle-iris title card
  - ripple hero
  - count-up bars
  - colour-block wipe
  - chat bubbles with Urdu/Balochi script
  - prompt → app assembling
  - check-mark + seeded confetti
  - flip comparison cards
  - skills diagram
  - outro

Rules HyperFrames enforces: one paused GSAP timeline registered as `window.__timelines["fsc"]`
(matches `data-composition-id`), no `Math.random`/`Date.now` (use a seeded PRNG), fonts only from local
files, animate transforms/opacity rather than layout.

### Audio

`scripts/music.py` synthesises an original lo-fi bed (C–G–Am–F, 88 BPM), so there is no copyright claim and no credit
is needed. `scripts/sfx.py` synthesises whoosh / pop / ding / hit / rise / tick / flash at the times in
`sfx_events.json` (`[[seconds, "kind", gain], ...]`). To use a YouTube Audio Library track instead, put it under
`final_no_music.mp4` in any editor and add the attribution the library asks for.

## Notes

- Captions are English (Whisper translate mode), because Urdu/Hindi script output from this model is unreliable.
- Caption timing is distributed across each chunk's duration (no word-level timestamps), good enough at 2–4 s chunks.
- The upscale from phone resolution sharpens the image, but it can't add real detail. Record at 1080p or higher when possible.

## Ideas for the next videos

- word-level caption timing (forced alignment)
- reusable scene sub-compositions (search, chat, bars…) so `index.html` stays small
- auto-suggest drop list (repeated sentences, quiet chunks)
- brand intro/outro sting
