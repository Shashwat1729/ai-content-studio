# Video-generation skill audit (2026-12-15)

## Finding
**No video-generation skill was installed on this machine.** Searched `~/.claude/skills`, plugin caches,
project folders, claude.ai skills (no results) and the plugin directory.

The user confirmed the intended one is the viral "Zack" skill. Identified as **`zach-d-films`** in
https://github.com/artemnovitckii/claude-animation-skills (MIT). Third-party listings describe it; I found no
independent proof of how viral it is.

Vendored copy: `skills/claude-animation-skills/`, pinned at `e225238a715e5533c0c8f1579eb159a2b849760a`.
Not installed into `~/.claude/skills`, and upstream `install.sh`/`setup.sh` were not run.

## What it does (from reading the code, then running our adaptation)
| Question | Answer |
|---|---|
| Real animation? | Yes: three.js scenes rendered frame by frame in headless Chromium |
| 3D? | Yes, procedural low-poly-to-smooth cartoon objects and one poseable human rig |
| Image generation? | None. Every object is code; canvas textures only |
| Motion | Keyframes and functions of time; no physics engine, no motion capture |
| Narration | Upstream: Kokoro, English voices, `lang` hard-coded to en-us |
| Subtitles | Upstream: burned-in word captions from Parakeet timings (English-only model) |
| Editing | One `shots.js` per video; ffmpeg mux. No music or sound effects |
| Output | Upstream renders 720x1280 and upscales |
| Integrations | Node, Python, ffmpeg, local models. No API keys |
| Cost | No usage charges. Claude Code usage only |

## Limits that matter
- **Every new topic needs new scene code and often new props.** This is the main cost per video.
- Look is stylised toy-like 3D, well below the polish of studio Blender work.
- The human rig is simple: visible joints, adult proportions, limited facial acting.

## Other candidates, not used
- kaomei/explainer-video (MIT, 100+ style templates): broader, but 226 MB and not reference-specific. Worth revisiting.
- Anil-matcha/zack-d-films-ai-video-generator: uses paid MuAPI/Veo. Excluded by the no-new-paid-services rule.
- ManyMotions, Abracadabrax and VideoDB plugins: account credits. Excluded for the same reason.

## Test status
**Upstream, unmodified:** run on this Mac on 2026-12-15 from a throwaway copy of `engine/`, using our node
packages and ffmpeg binary. Four stills and a 2 s silent clip rendered (0.3-1.7 s per frame); see
`skill_test/`. Not tested: its full 29.5 s render, its voice step and its Parakeet captioning (English only).

**Adapted:** `engine/` + `pipeline/` produced video 1 end to end. See `skills/ADAPTER.md`.

Gotcha found: three.js r169 `ConeGeometry` drops half its side triangles. Use a cylinder with a tiny top radius.

## 2026-12-15: retired

The upstream three.js skill and our adaptation of it (`engine/`, `skills/`) were removed. Its primitive-built,
mannequin look could not reach the target style. Production now uses Blender with MakeHuman CC0 assets
(`blender/`, `.claude/skills/explainer-short/`). Upstream reference for anyone who wants it:
https://github.com/artemnovitckii/claude-animation-skills at `e225238a715e5533c0c8f1579eb159a2b849760a` (MIT).
