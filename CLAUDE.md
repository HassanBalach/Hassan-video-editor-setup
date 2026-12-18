# Hassan video editor setup

This repo turns Hassan's raw talking-head videos into edited, animated shorts in two styles.

- For any video edit request, follow the skill `.claude/skills/hassan-video-edit/SKILL.md`.
- There are two named styles: **Google Soft** and **Bold Cinema**. Always ask Hassan which one before editing,
  unless he already named it.
- Layout: `scripts/` shared pipeline, `shared/` fonts + GSAP, `styles/<style>/` rules + template,
  `projects/<style>/<name>/` every edited video sorted by style, `work/<name>/` scratch (ignored).
- Start every new video with `scripts/new.sh <raw.mp4> <name>`, then `scripts/stage.sh work/<name> <style> <name>`.
- Commit project sources (captions.json, sfx_events.json, public/index.html, captions.js). Never commit video,
  audio, models or node_modules (see `.gitignore`).
- **Pro voice on every video, both styles** (Hassan's rule): `scripts/voice.py` natural preset — no noise
  reduction. `scripts/mix.sh` makes it automatically if missing and never uses the old denoised audio.
- To download a reference reel / video from a link: `yt-dlp` (installed by `./setup.sh`), into `work/refs/`.
  See "Downloading reference videos" in the skill.
- Reply to Hassan in English, short and plain.
