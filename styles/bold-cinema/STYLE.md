# Style 2 — "Bold Cinema"

**Voice:** always the natural pro voice (`scripts/voice.py`, applied automatically by `mix.sh`) — same as the other style.

First used for reel-5 (`projects/bold-cinema/reel-5` is the full reference). Template:
`styles/bold-cinema/template/index.html` (`scripts/stage.sh <work> bold-cinema <name>`). Hassan's words: the text "put life into the video", the face must
"never stand still", and B-rolls must feel "part of the video".

Look: face full-screen the whole time, big stacked uppercase League Spartan text in white / yellow / orange /
sky / hot red, no boxes or pills, dynamic camera (punch-ins, pushes, shakes, flashes), dark frosted-glass
B-rolls with zoom-through transitions, cinematic SFX (boom, riser, heartbeat, buzz, glitch, coin, shutter).

## Text: "Bold Stack"

Unlike Google Soft there are no Google colours, four-dot rows or small white boxes/pills (Hassan found them
"awkward" for this look). The text design is **Bold Stack**:
- Font: League Spartan 900/800 (`shared/fonts/LeagueSpartan-*.woff2`), UPPERCASE, line-height 0.88.
- **Stacks** at the key lines: 2–4 lines of different sizes (100–300 px) centred over the chest (top ~900,
  never over the face), colours white / yellow #ffe11a / orange #ff9f1c / sky #5bc8f5 / hot red #ff5a36 for
  fear/fail words. Each line slams in (y 70, scale 1.3, blur 12 → 0, 0.32 s expo.out) on the spoken word;
  a soft dark gradient (`#shade`) fades in over the lower half while a stack is up.
- **Captions**: 66 px League Spartan 800 uppercase white, keyword in yellow/sky/orange, text shadow only —
  **no box behind**. Hide captions (hide.json) while a stack shows the same line.
- No pills, no cards with white backgrounds, no Google dots/rings. Face stays full-screen; one small
  progress badge (e.g. "DAY 01 / 30") is fine.

## Dynamic camera + blended B-roll

The face must never sit still. Reference: `projects/bold-cinema/reel-5/public/index.html` (helpers `snap`, `move`, `drift`,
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
