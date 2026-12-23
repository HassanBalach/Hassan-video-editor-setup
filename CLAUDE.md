# Hassan video editor setup

This repo turns Hassan's raw talking-head videos into edited, animated shorts in three styles.

- For any video edit request, follow the skill `.claude/skills/hassan-video-edit/SKILL.md`.
- There are three named styles: **Google Soft**, **Bold Cinema** and **Simple Natural**. Always ask Hassan which one before editing,
  unless he already named it.
- Layout: `scripts/` shared pipeline, `shared/` fonts + GSAP, `styles/<style>/` rules + template,
  `projects/<style>/<name>/` every edited video sorted by style, `work/<name>/` scratch (ignored).
- Start every new video with `scripts/new.sh <raw.mp4> <name>`, then `scripts/stage.sh work/<name> <style> <name>`.
- Commit project sources (captions.json, sfx_events.json, public/index.html, captions.js). Never commit video,
  audio, models or node_modules (see `.gitignore`).
- **Pro voice on every video, both styles** (Hassan's rule): `scripts/voice.py` natural preset — no noise
  reduction. `scripts/mix.sh` makes it automatically if missing and never uses the old denoised audio.
- Deliver **only the with-music video** (`final_with_music.mp4`) unless Hassan asks for the no-music one by name.
- Reply to Hassan in English, short and plain.
