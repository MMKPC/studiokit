# How the Pipeline Works

## Overview

This pipeline chains 4 tools together so that AI generates professional UI — not from guessing, but from structured design knowledge.

```
User Prompt
    │
    ▼
┌─────────────────────────┐
│  Google Stitch MCP      │  Generates the visual design first (HTML/CSS screens)
│                         │  via your GCP project + Stitch API
└─────────────────────────┘
    │
    ▼
┌─────────────────────────┐
│  UI UX Pro Max          │  Applies 100 industry-specific design rules.
│                         │  Picks the right colors, fonts, layout, style,
│                         │  and eliminates anti-patterns before code is written.
└─────────────────────────┘
    │
    ▼
┌─────────────────────────┐
│  Nano-Banana 2 / Gemini │  Generates consistent visual reference assets,
│                         │  mockup images, and illustrations via Gemini API.
└─────────────────────────┘
    │
    ▼
┌─────────────────────────┐
│  21st.dev Magic MCP     │  Replaces generated HTML with real, production-grade,
│                         │  animated React/Tailwind components from a curated library.
└─────────────────────────┘
    │
    ▼
Production-ready UI
(React / Next.js / Tailwind — deployable immediately)
```

---

## Why This Produces Professional Output

Most AI tools guess the design. This pipeline knows the design before generating a single line of code.

- **Stitch** provides a real rendered design reference, not a guess
- **UI UX Pro Max** has 67 UI styles, 96 color palettes, 57 font pairings, and 100 industry rules
- **Nano-Banana 2** generates consistent visual assets matched to the design system
- **21st.dev** pulls from thousands of real, production-tested, animated components

The AI assembles known quality pieces instead of inventing everything from scratch.

---

## Supported Output Stacks

| Stack | Status |
|-------|--------|
| Next.js + Tailwind | ✅ Recommended |
| React + Tailwind | ✅ Supported |
| HTML + Tailwind | ✅ Supported |
| Astro | ✅ Supported |
| Vue / Nuxt | ✅ Supported |
| Svelte | ✅ Supported |

---

## Phase 2 — Game UI (Planned)

The same pipeline can be extended for Unreal Engine UI generation via VibeUE:

```
Pipeline output → VibeUE → UMG Widgets in Unreal
                         + ComfyUI for game art assets
```

See `docs/GAME_UI_ROADMAP.md` for details.
