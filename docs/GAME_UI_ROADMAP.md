# Game UI Roadmap (Phase 2)

## Status: Planned

Phase 1 of this pipeline targets web UI (React, Next.js, Tailwind).
Phase 2 extends the same pipeline to generate UI for Unreal Engine.

---

## The Extension

```
Phase 1 Pipeline Output (HTML/CSS/React)
    │
    ▼
VibeUE (MCP bridge → Unreal Engine)
    │
    ▼
UMG Widgets generated inside Unreal
    +
ComfyUI (game-quality art assets, textures, UI illustrations)
    │
    ▼
Production game UI inside Unreal Engine
```

---

## Additional Tools for Phase 2

| Tool | Role |
|------|------|
| **VibeUE** | MCP server that bridges AI directly into Unreal Engine — executes Python/Blueprints |
| **ComfyUI** | Stable Diffusion workflow tool for generating game-quality UI art, textures, icons |
| **Unreal UMG** | Unreal's native UI system — widgets, Blueprints, Slate |

---

## What Stays the Same

- UI UX Pro Max design intelligence (style rules still apply)
- Nano-Banana / Gemini for visual reference generation
- Prompt-to-output workflow

---

## What Changes

- Output target: UMG widget hierarchy instead of React components
- Asset pipeline: ComfyUI instead of 21st.dev for visual assets
- IDE bridge: VibeUE MCP instead of 21st.dev Magic MCP

---

## Notes

VibeUE is already available and functional. The main work for Phase 2 is:
1. Mapping UI UX Pro Max style outputs to UMG widget properties
2. Building a ComfyUI workflow for consistent game UI art generation
3. Writing a prompt template specifically for game UI context

This will be developed after Phase 1 (web pipeline) is validated in production.
