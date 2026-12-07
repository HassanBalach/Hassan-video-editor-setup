# Style 1 — "Google Soft"

**Voice:** always the natural pro voice (`scripts/voice.py`, applied automatically by `mix.sh`) — same as the other style.

Used for reels 1–4 (`projects/google-soft/`: fsc-after-what-next, reel-2, reel-3, reel-4). Template:
`styles/google-soft/template/index.html`.
Read `style-guide.md` (palette, safe zones, motion, SFX) and `scene-patterns.md` before building scenes.

Look: light paper canvas with soft colour blobs, Google palette (#4285f4 / #ea4335 / #fbbc05 / #34a853),
Outfit font, white pills and cards, captions in a white pill, four-dot motifs. The video morphs between
`full`, `card` (rounded top card + panel below) and `pip` (circle with a spinning colour ring). Soft Material
easing, pops / dings / soft swooshes. B-roll = light paper layers that slide up over the video.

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

## B-roll (light, slide-up)

Hassan wants B-roll in his edits. Stock sites (Pexels, Pixabay, YouTube, Wikimedia, archive.org) are blocked
from cloud sessions, so offer: **A** animated B-roll built in HyperFrames (default), **B** clips he records or
downloads himself, **C** allow Pexels for the environment + a Pexels API key via the secure credential form.

Animated B-roll rules (see `projects/google-soft/reel-3` for five working examples: maze, road of people, stairs climb,
start button + cursor, ? → ✓ rows):
- a full-screen `.broll` layer (paper background + dot grid) that slides up over the video
  (`broll(sel, tin, tout)`: `yPercent 100 → 0 → -100`, 0.5 s `power3.inOut`); voice and captions keep going
- 2–4 s each, roughly a third of the runtime at most, placed on lines where *showing* beats your face
  (metaphors, "everyone…", "take action", lists); keep the face on personal / emotional lines and the CTA
- each B-roll has a kicker + title at the top (y 160–300) and one visual metaphor in y 400–1500
- change the video mode (card / pip / full) with `tl.set` while a B-roll or hero covers the screen
- generic UI only: no real logos; a chat-app look is fine but no WhatsApp/brand logo

## Google Soft lessons
- Flex pills put a `gap` between every text node and span; wrap mixed text in one `<span>`.
- Pills over the pip circle: put them at y 580 (under the circle), never at the top (y 160) in pip mode.
- An SVG path with a round linecap shows a dot before `drawPath` starts — keep it `opacity: 0` until the draw.
- The template already animates the background blobs; don't add a second blob tween in the scenes block.
- Dominoes / falling objects: rotate around the bottom corner only until they touch the next one (~24°), last ~80°.
- No Google logo, wordmark or product names — "Google style" means the palette, the motion and the shapes only.
