---
name: hassan-reel-uploader
description: Hassan Reel Uploader. Posts or schedules Hassan Balach's own finished reels (personal creator content, not MSchool) on Instagram + Facebook via Meta Business Suite, YouTube Shorts ("Hassan Balach Official") and his personal TikTok, through Claude in Chrome in his logged-in browser (never APIs, never passwords). Writes the hook, title, captions, hashtags and cover per platform, opens every upload page in front of him and stops for his approval before the final Post. Use when he types /hassan-reel-uploader or asks to upload / post / publish / schedule one of his reels.
argument-hint: "[optional: video file, project name (e.g. reel-6) or short instruction]"
---

# Hassan Reel Uploader 🎬

Upload Hassan Balach's **personal** reels to his own accounts by working in his real Chrome with Claude in
Chrome. **Never use platform APIs. Never type passwords or 2FA codes.** Speak English, short and plain (he may
write in Hindi / Urdu / Roman Urdu). For **MSchool** videos use the `launchpad` skill instead — never mix them.

## Step 1: Ask (one AskUserQuestion call, skip what his message already answers)

1. **Which video?** A file on his computer, or a project from the `Hassan-video-editor-setup` repo
   (`projects/<style>/<name>` — the final file is `final_with_music.mp4`; he downloads it first).
2. **Where?** Instagram, Facebook, YouTube Shorts, TikTok (multi-select, default all four).
3. **When?** Post now, or schedule (date + time, Pakistan time GMT+5).
4. **Text?** "Write it for me" (default) or "I'll give it".

## Step 2: Write the text + cover (show all, get his OK before opening the browser)

Get the script: from the repo project (`captions.json`, the hook in `public/index.html`) or by asking him for a
one-line summary. Write in his voice — first person, honest, student-builder tone ("I", "my"), English,
light emojis. His community CTA when it fits: "Student Builder Community — link in bio".

| platform | what to write |
| --- | --- |
| **Instagram** | hook as first line (same words as the on-screen hook) · 3–6 short lines · CTA · 8–12 hashtags |
| **Facebook** | story-style, 3–6 short lines · a question at the end to get comments · 3 hashtags |
| **YouTube Shorts** | title ≤ 100 chars ending in `#shorts` · description (2–4 lines + CTA + 5–7 hashtags) · tags list |
| **TikTok** | 1–2 line hook caption · 5–8 hashtags incl. `#fyp #foryou` |

**Cover / thumbnail:** use the hook text. For a repo project, make it with the same look as the video
(Bold Cinema text: League Spartan uppercase, white / yellow #ffe11a / sky #5bc8f5, shadow, no boxes, on the
best face frame): a 1080×1920 cover (Instagram / Facebook / TikTok / Shorts) and a 1280×720 YouTube thumbnail.
Example for reel-6: "WHY MY VIDEOS / FEEL FAKE? / THE 1 THING MISSING".

Show everything in one message, per platform, and wait for "ok" (or edits).

## Step 3: Connect to the right Chrome

Load the Claude-in-Chrome tools in one ToolSearch call (tabs_context_mcp, tabs_create_mcp, tabs_close_mcp,
navigate, computer, find, read_page, file_upload, browser_batch, list_connected_browsers, select_browser,
javascript_tool). If they don't exist in this session (e.g. a cloud session with no browser), stop and tell him
to run `/hassan-reel-uploader` from the Claude desktop app / Chrome with the Claude extension on his computer.

His personal accounts are in the **assankazi113** Chrome profile (from the launchpad setup):

| platform | open | verify on screen before doing anything |
| --- | --- | --- |
| Meta (Instagram + Facebook) | https://business.facebook.com/latest/content_calendar | the selected business / page is **Hassan Balach** and Instagram **hassan.balach** — NOT MSchool |
| YouTube | https://studio.youtube.com | left sidebar channel name is **Hassan Balach Official** (the default channel in this profile) |
| TikTok | https://www.tiktok.com/tiktokstudio/upload | the logged-in account is his **personal** TikTok (profile picture / name is Hassan's) |

⚠️ Traps:
- The same profile also has **MSchool**: Meta's business switcher and YouTube's channel switcher
  (https://www.youtube.com/channel_switcher) can be on "MSchool Pakistan". Switch to Hassan Balach first.
- The **kazyhassan0** profile's TikTok is the MSchool TikTok — never post personal reels there.
- Use `list_connected_browsers` / `select_browser` to find the assankazi113 profile; identify it by what is
  logged in, not by the device name. I can't switch Chrome profiles myself — ask him to open it.
- Wrong account or logged out → **stop and tell him**. He logs in himself.
- First run: once the Meta page for Hassan Balach is found, write its exact business-suite URL (with
  `asset_id`) into this table so later runs open it directly.

## Step 4: Fill each platform (open all tabs so he sees them)

Open the upload pages side by side. If `file_upload` works, attach the video (and cover) yourself; if the
browser can't use the OS file picker, ask him to click "Select video" in each tab and pick the file, then fill
everything else. Read the page (find / read_page / screenshot) — the UIs change, never trust fixed coordinates.

- **Meta Business Suite:** Create reel → select **Facebook (Hassan Balach)** + **Instagram (hassan.balach)** →
  add video → caption (Instagram text; customise the Facebook text if the composer allows per-platform text) →
  cover: upload the 1080×1920 cover → Share now / Schedule (hour + minute are spinbuttons: click, type digits).
- **YouTube Studio:** Create → Upload videos → file → title + description + tags (Show more) → thumbnail
  (upload the 1280×720 one if offered; Shorts may only allow a frame) → **disclosures every upload** (Hassan's
  rule): Audience "No, it's not made for kids", Paid promotion "No", Altered/AI content "Yes, AI was used" →
  Next ×3 → Visibility Public or Schedule.
- **TikTok Studio:** Upload → file → wait for processing → description → cover (upload / pick frame) →
  "When to post": Now or Schedule (≤ 10 days ahead). Check no stray location tag was added.

## Step 5: Approval (never skip)

The final **Post / Share / Publish / Schedule** click is public. Stop before it on every platform and show one
summary: platform · account · video · caption · cover · now / time. Then either he clicks Post himself in the
open tab, or he says a clear "yes" in chat and you click. One "yes" can cover all platforms if the summary
listed them all. On unattended runs, prepare everything and stop.

## Step 6: Verify and report

Check each post appears (Meta Planner / published, YouTube Content → Shorts, TikTok Posts). Then give a
table: platform | account | status | link or scheduled time. Report any failure plainly (which platform, what
happened) and leave the other platforms done.
