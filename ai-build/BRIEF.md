# AI inflection points — research brief

We are building an interactive timeline page, "AI Inflection Points". One root lane (AI foundations and general-purpose models) branches into media lanes:

- `ai` — root: foundations + general-purpose model releases (LLMs, reasoning models, open-weight models)
- `writing` — text, journalism, translation, chat-for-writing
- `audio` — speech recognition, voice synthesis/cloning, music generation
- `images` — image generation, photo editing
- `graphic` — graphic/visual design tools (typography in images, layout, vector, brand, Canva/Figma/Adobe AI features)
- `video` — video generation, editing, VFX
- `code` — code generation, AI coding tools, prompt-to-UI, agents that write software
- `xr` — extended reality: 3D/world generation (NeRF, Gaussian splatting, world models like Genie), AI in AR/VR glasses and headsets

The user wants: **major model releases and what each one solved** (what was hard or impossible before it), plus inflection points in how work is done. Titles use the style "Name: what it changed", e.g. "Stable Diffusion: image AI on your own computer", "Whisper: reliable transcripts and subtitles", "o1: models that think before answering". Keep titles ≤ ~50 characters.

Existing rows (already on the page; do NOT duplicate them, but you may propose a lane for each): see existing.txt in this folder.

## Output
Write a JSON array to the output file named in your prompt. Each element:

```
["lane", year_decimal, "date label", "Title: what it changed", "Note: 1–3 plain sentences. Say what problem it solved or what changed in practice.", "Professionals: dated adoption milestone or empty", "Public: dated adoption milestone or empty", "flags", "sources", "kind"]
```

- year_decimal: e.g. 14 Mar 2023 → 2023.2 (month/12 roughly; day precision not needed). Must be unique-ish; fine if two share.
- flags: "k" for a key inflection point (use sparingly, ~1 in 6), "c" if the date or claim is contested/uncertain, "" otherwise.
- sources: "|"-separated; Wikipedia as `W:Article_slug`, otherwise full URLs (official announcement/blog preferred). At least one per row.
- kind: "tool" (new tool/model), "practice" (change in how work is done), or "fix" (solves a known problem/limitation).
- Plain English, no hype. No em-dash-heavy prose.
- Verify every date with a web source. Today is 2026-12-01; include 2025–2026 releases only if you can verify them. If unsure, flag "c" or drop.

Also write a second file (same name with `.lanes.json`) mapping each existing title (exact text before nothing — the full title from existing.txt) to the lane you think it belongs in, ONLY if your task covers that lane. Format: {"title": "lane"}.
