# StudioKit

**Scaffold a production-ready Next.js site from a single text prompt. Two API keys. No cloud account required.**

> **Alpha release** — core pipeline works. 21st.dev component step is currently manual. Full automation coming in v1.0.

By [MMKPC Studios](https://mmkpcstudios.com) — Matt Mitchell © 2026

---

## How It Works

```
Your Prompt
    │
    ▼
Gemini 2.0 Flash  →  Generates all Next.js components (Hero, sections, Footer)
    │
    ▼
shadcn/ui         →  Wires in accessible, unstyled component primitives
    │
    ▼
21st.dev registry →  Replaces scaffolded UI with real production components
    │                 (AuroraBackground, GlowingEffect, TubeLightNavbar, etc.)
    ▼
npm run dev       →  Running site at localhost:3000
```

---

## Prerequisites

- [Node.js 18+](https://nodejs.org)
- A free [Gemini API key](https://aistudio.google.com/app/apikey) (Google AI Studio)
- A free [21st.dev API key](https://21st.dev/magic/console)

That's it. No GCP. No Docker. No cloud billing.

---

## Quick Start

### 1. Clone

```bash
git clone https://github.com/MMKPC/studiokit.git
cd studiokit
```

### 2. Install

```bash
npm install
```

### 3. Add Your Keys

```bash
cp .env.example .env
```

Open `.env` and fill in:

```env
GEMINI_API_KEY=your_key_here
TWENTY_FIRST_API_KEY=your_key_here
```

| Key | Where to get it | Cost |
|-----|----------------|------|
| `GEMINI_API_KEY` | [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) | Free |
| `TWENTY_FIRST_API_KEY` | [21st.dev/magic/console](https://21st.dev/magic/console) | Free tier available |

### 4. Generate a Site

```bash
node scripts/generate.js --prompt "SaaS analytics dashboard, dark mode, glassmorphism" --name my-dashboard
```

### 5. Run It

```bash
cd generated/my-dashboard
npm install
npm run dev
```

Opens at **http://localhost:3000**

### 6. Add 21st.dev Components (optional upgrade)

```bash
npx shadcn@latest init -d
npx shadcn@latest add "https://21st.dev/r/aceternity/aurora-background"
npx shadcn@latest add "https://21st.dev/r/ayushmxxn/tubelight-navbar"
```

Browse all components at [21st.dev](https://21st.dev).

---

## Example Prompts

```bash
# Game studio
node scripts/generate.js --prompt "AAA game development studio, dark cinematic theme, purple and cyan" --name game-studio

# SaaS
node scripts/generate.js --prompt "fintech analytics dashboard, glassmorphism, dark mode" --name fintech-dash

# Portfolio
node scripts/generate.js --prompt "creative developer portfolio, minimal, black and white with one accent color" --name portfolio

# Agency
node scripts/generate.js --prompt "design agency, bold typography, high contrast, editorial layout" --name agency
```

---

## The Stack

| Tool | Role | Docs |
|------|------|------|
| [Gemini 2.0 Flash](https://ai.google.dev/gemini-api/docs) | Code generation | Google AI Studio |
| [shadcn/ui](https://ui.shadcn.com) | Component primitives | `npx shadcn@latest` |
| [21st.dev](https://21st.dev) | Production UI components | `npx shadcn@latest add <url>` |
| [Next.js 14](https://nextjs.org/docs) | App framework | Vercel |
| [Tailwind CSS](https://tailwindcss.com/docs) | Styling | Tailwind Labs |
| [framer-motion](https://www.framer.com/motion/) | Animations | Framer |

---

## What Gets Generated

For every `--prompt`, the pipeline outputs a complete Next.js 14 project with:

- `app/page.tsx` — main page with navbar
- `app/layout.tsx` — root layout with metadata
- `app/globals.css` — base styles + CSS keyframe animations
- `components/Hero.tsx` — full-viewport hero with particles
- `components/GamesShowcase.tsx` (or equivalent) — feature/product section
- `components/About.tsx` — about/stats section
- `components/Careers.tsx` — CTA / team / roles section  
- `components/Footer.tsx` — links, socials, newsletter
- `public/images/` — placeholder stubs (swap in your own assets)
- `package.json`, `tsconfig.json`, `tailwind.config.ts`, `next.config.ts`

---

## About Images

The pipeline generates CSS gradient fallbacks for all image slots. To add real images:

1. Drop `.png` or `.jpg` files into `generated/<name>/public/images/`
2. Name them to match: `hero-bg.png`, `game-card-1.png`, `game-card-2.png`, `studio-bg.png`

For AI-generated images, [Ideogram](https://ideogram.ai), [Midjourney](https://midjourney.com), or [Adobe Firefly](https://firefly.adobe.com) all work well.

---

## Roadmap

- [x] CLI generator (Gemini + shadcn + 21st.dev)
- [ ] Interactive prompt wizard (`npm run create`)
- [ ] Multi-page support (landing + inner pages)
- [ ] Deploy step (`npx vercel` integration)

---

## License

MIT — use freely, build openly.

---

*StudioKit is an open-source project by [MMKPC Studios](https://mmkpcstudios.com). Built by Matt Mitchell, 2026.*
