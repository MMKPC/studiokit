#!/usr/bin/env node
/**
 * AI UI Pipeline — generate.js
 * ─────────────────────────────────────────────────────────────────────────────
 * Uses the Gemini API (google/generative-ai) to:
 *   1. Generate complete Next.js / React / Tailwind component code
 *   2. Scaffold a ready-to-run app in generated/<site-name>/
 *
 * No GCP account. No gcloud. One API key.
 *
 * Usage:
 *   node scripts/generate.js --prompt "SaaS analytics dashboard" --name my-site
 *   node scripts/generate.js  (uses built-in default prompt)
 *
 * Keys needed (.env):
 *   GEMINI_API_KEY     — https://aistudio.google.com/app/apikey  (free)
 *   TWENTY_FIRST_API_KEY — https://21st.dev/magic/console
 * ─────────────────────────────────────────────────────────────────────────────
 */

import 'dotenv/config';
import { GoogleGenerativeAI } from '@google/generative-ai';
import fs from 'fs-extra';
import path from 'path';

// ─── CLI Args ────────────────────────────────────────────────────────────────
const args = process.argv.slice(2);
const getArg = (flag) => {
  const i = args.indexOf(flag);
  return i !== -1 ? args[i + 1] : null;
};

const SITE_NAME = getArg('--name') || 'my-site';
const USER_PROMPT = getArg('--prompt') || `
  A high-end AAA game development studio website.
  Dark theme with deep black background (#0a0a0f).
  Electric purple (#8b5cf6) and neon cyan (#22d3ee) accents.
  Sections: Hero with cinematic title, Games Showcase, About Studio, Careers, Contact.
  Style: Epic Games meets CD Projekt Red — brutal, cinematic, premium.
  Animations: particle effects, glitch text, parallax.
`;

const OUT_DIR = path.resolve('generated', SITE_NAME);
const IMAGES_DIR = path.join(OUT_DIR, 'public', 'images');
const COMPONENTS_DIR = path.join(OUT_DIR, 'components');
const APP_DIR = path.join(OUT_DIR, 'app');

// ─── Config ──────────────────────────────────────────────────────────────────
const GEMINI_API_KEY = process.env.GEMINI_API_KEY;
const GEMINI_MODEL = 'gemini-2.0-flash';

// ─── Helpers ─────────────────────────────────────────────────────────────────
const log = (msg, icon = '→') => console.log(`\n${icon}  ${msg}`);
const ok  = (msg) => console.log(`✅ ${msg}`);
const err = (msg) => console.error(`❌ ${msg}`);

// ─── Step 1: Write placeholder image stubs ───────────────────────────────────
// Imagen 3 requires Vertex AI (GCP). We skip it here so anyone with a
// Gemini API key can run this without a cloud account. The generated
// components use CSS gradients as visual fallback when no image file exists.
async function writePlaceholders() {
  log('Preparing image placeholders (CSS gradients used as fallback)...', '🎨');
  await fs.ensureDir(IMAGES_DIR);

  const placeholders = ['hero-bg', 'game-card-1', 'game-card-2', 'studio-bg'];
  for (const name of placeholders) {
    await fs.writeFile(
      path.join(IMAGES_DIR, `${name}.txt`),
      `PLACEHOLDER: ${name} — replace with your own asset or integrate Imagen 3 via Vertex AI.\n` +
      `See: https://cloud.google.com/vertex-ai/generative-ai/docs/image/generate-images`
    );
  }

  ok('Placeholder stubs written — add real images to public/images/ any time');
  return placeholders.map(name => ({ name, file: `${name}.txt`, isPlaceholder: true }));
}

// ─── Step 2: Generate Next.js code with Gemini ────────────────────────────────
async function generateCode(genAI, imageResults) {
  log('Generating Next.js components with Gemini 2.0 Flash...', '⚡');

  const model = genAI.getGenerativeModel({ model: GEMINI_MODEL });

  const hasRealImages = imageResults.some(r => !r.isPlaceholder);
  const imageNote = hasRealImages
    ? `Images have been generated and saved at: ${imageResults.filter(r => !r.isPlaceholder).map(r => `/images/${r.file}`).join(', ')}`
    : `Images are placeholders — use gradient backgrounds as fallback for: ${imageResults.map(r => r.name).join(', ')}`;

  const systemPrompt = `You are an expert Next.js 14 developer building production-quality websites.
Generate complete, working code with ZERO placeholders. Every section must be fully implemented.
Use Tailwind CSS for all styling. Use TypeScript.
For animations, use inline CSS animations or framer-motion-style CSS keyframes in <style jsx>.
Do NOT use external libraries except what's in a standard Next.js + Tailwind setup.
Output ONLY the file contents, no explanations, no markdown fences.`;

  // Generate each component separately for quality
  const components = [
    {
      name: 'Hero',
      file: 'components/Hero.tsx',
      instruction: `Create a Hero component for a ${USER_PROMPT}.
        ${imageNote}
        Requirements:
        - Full viewport height (h-screen)
        - Animated floating particles (pure CSS, at least 20 particles)
        - Glitch text effect on the studio name "NEXUS GAMES"
        - Tagline: "We Build Worlds" with fade-in animation
        - CTA buttons: "View Our Games" (primary, purple gradient) + "Watch Reel" (outline)  
        - Animated cyan/purple gradient overlay
        - Hero background: ${hasRealImages ? 'use img with src="/images/hero-bg.png"' : 'use CSS radial-gradient with deep purples and blacks'}
        - Scroll indicator arrow at bottom`
    },
    {
      name: 'GamesShowcase',
      file: 'components/GamesShowcase.tsx',
      instruction: `Create a GamesShowcase component — cinematic games grid.
        Requirements:
        - Section title "OUR WORLDS" with purple underline accent
        - 3 game cards in a responsive grid (md:grid-cols-3)
        - Each card: game image/gradient bg, studio name, genre badge, description, "EXPLORE" button
        - Cards: hover scale + glow border effect (box-shadow cyan glow)
        - Game names: "VOID PROTOCOL", "EMBERGLASS", "PARALLAX"
        - Each card has a distinct gradient: dark purple/blue, dark teal/green, dark red/orange
        - ${hasRealImages ? 'Use /images/game-card-1.png and /images/game-card-2.png for first two cards' : 'Use CSS gradients for all cards'}`
    },
    {
      name: 'About',
      file: 'components/About.tsx',
      instruction: `Create an About component for the game studio.
        Requirements:
        - Two column layout: left = text, right = stats grid
        - Studio founded 2015, 200+ team members, 12 shipped titles, 50M+ players
        - Stats displayed as large numbers with cyan color + labels underneath  
        - Description: passionate about crafting immersive worlds, based in San Francisco
        - ${hasRealImages ? 'Background: /images/studio-bg.png with dark overlay' : 'Dark bg with subtle grid pattern via CSS'}
        - "Our Story" and "Join the Team" CTA buttons`
    },
    {
      name: 'Careers',
      file: 'components/Careers.tsx',
      instruction: `Create a Careers section component.
        Requirements:
        - Section title "BUILD WITH US"
        - 4 open role cards: Lead Game Designer, Senior Unreal Engineer, VFX Artist, Narrative Director
        - Each card: role title, department badge, location (Remote/SF), apply button
        - Cards on dark bg with subtle purple border
        - "See All Openings" button at bottom`
    },
    {
      name: 'Footer',
      file: 'components/Footer.tsx',
      instruction: `Create a Footer component.
        Requirements:
        - Dark background (#050508)
        - Logo "NEXUS GAMES" in purple
        - 4 link columns: Games, Studio, Careers, Legal
        - Social icons (Twitter/X, Discord, YouTube, Instagram) as SVG inline icons
        - Copyright line
        - Newsletter signup: email input + Subscribe button
        - Thin cyan top border`
    }
  ];

  const generatedFiles = {};

  for (const comp of components) {
    log(`  Generating ${comp.name}...`, '  📝');
    try {
      const result = await model.generateContent([
        { text: systemPrompt },
        { text: comp.instruction }
      ]);
      const code = result.response.text();
      generatedFiles[comp.file] = code;
      ok(`${comp.name} done (${code.length} chars)`);
    } catch (e) {
      err(`${comp.name} failed: ${e.message}`);
      generatedFiles[comp.file] = `// Generation failed for ${comp.name}: ${e.message}\nexport default function ${comp.name}() { return <div>{/* ${comp.name} */}</div>; }`;
    }
  }

  // Generate the main page
  log('  Generating main page (app/page.tsx)...', '  📝');
  try {
    const pageResult = await model.generateContent([
      { text: systemPrompt },
      { text: `Create the Next.js 14 app/page.tsx that imports and composes all these components:
        Hero, GamesShowcase, About, Careers, Footer.
        Also create a sticky top navbar with: logo "NEXUS GAMES", nav links (Games, About, Careers, Contact),
        and a "Play Now" CTA button. Navbar should be transparent at top, dark with blur on scroll.
        Use useEffect + scroll listener for navbar behavior.
        Background: bg-[#0a0a0f] for the whole page.
        Import components from '@/components/Hero', '@/components/GamesShowcase', etc.
        This is a "use client" component because of the scroll handler.` }
    ]);
    generatedFiles['app/page.tsx'] = pageResult.response.text();
    ok('page.tsx done');
  } catch (e) {
    err(`page.tsx failed: ${e.message}`);
  }

  // Generate layout and globals
  const layoutCode = `import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'NEXUS GAMES — We Build Worlds',
  description: 'AAA game development studio crafting immersive digital worlds',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={inter.className} style={{ backgroundColor: '#0a0a0f', color: '#ffffff' }}>
        {children}
      </body>
    </html>
  )
}
`;

  const globalsCSS = `@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --purple: #8b5cf6;
  --cyan: #22d3ee;
  --dark: #0a0a0f;
  --dark-2: #12121a;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

html { scroll-behavior: smooth; }

body {
  background-color: var(--dark);
  color: #ffffff;
  font-family: 'Inter', sans-serif;
  overflow-x: hidden;
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--dark); }
::-webkit-scrollbar-thumb { background: var(--purple); border-radius: 2px; }

/* Glitch animation */
@keyframes glitch {
  0%, 100% { transform: translate(0); }
  20% { transform: translate(-2px, 1px); filter: hue-rotate(90deg); }
  40% { transform: translate(2px, -1px); }
  60% { transform: translate(-1px, 2px); filter: hue-rotate(-90deg); }
  80% { transform: translate(1px, -2px); }
}

/* Particle float */
@keyframes float {
  0%, 100% { transform: translateY(0px) translateX(0px); opacity: 0; }
  10% { opacity: 1; }
  90% { opacity: 1; }
  100% { transform: translateY(-100vh) translateX(var(--drift, 20px)); opacity: 0; }
}

/* Fade in up */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Pulse glow */
@keyframes pulseGlow {
  0%, 100% { box-shadow: 0 0 20px rgba(139, 92, 246, 0.3); }
  50% { box-shadow: 0 0 40px rgba(139, 92, 246, 0.7), 0 0 80px rgba(34, 211, 238, 0.3); }
}

.animate-glitch { animation: glitch 3s infinite; }
.animate-fadeInUp { animation: fadeInUp 0.8s ease forwards; }
.animate-pulseGlow { animation: pulseGlow 3s ease-in-out infinite; }
`;

  generatedFiles['app/layout.tsx'] = layoutCode;
  generatedFiles['app/globals.css'] = globalsCSS;

  return generatedFiles;
}

// ─── Step 3: Scaffold Next.js project ────────────────────────────────────────
async function scaffoldProject(files, imageResults) {
  log(`Scaffolding Next.js project at generated/${SITE_NAME}/...`, '🏗️');

  await fs.ensureDir(OUT_DIR);
  await fs.ensureDir(COMPONENTS_DIR);
  await fs.ensureDir(APP_DIR);
  await fs.ensureDir(path.join(OUT_DIR, 'public', 'images'));

  // Write package.json
  const pkg = {
    name: SITE_NAME,
    version: '0.1.0',
    private: true,
    scripts: {
      dev: 'next dev',
      build: 'next build',
      start: 'next start'
    },
    dependencies: {
      next: '14.2.0',
      react: '^18',
      'react-dom': '^18'
    },
    devDependencies: {
      typescript: '^5',
      '@types/node': '^20',
      '@types/react': '^18',
      '@types/react-dom': '^18',
      autoprefixer: '^10',
      postcss: '^8',
      tailwindcss: '^3'
    }
  };
  await fs.writeJson(path.join(OUT_DIR, 'package.json'), pkg, { spaces: 2 });

  // Write tsconfig
  const tsconfig = {
    compilerOptions: {
      target: 'es5', lib: ['dom', 'dom.iterable', 'esnext'],
      allowJs: true, skipLibCheck: true, strict: true,
      noEmit: true, esModuleInterop: true, module: 'esnext',
      moduleResolution: 'bundler', resolveJsonModule: true,
      isolatedModules: true, jsx: 'preserve', incremental: true,
      plugins: [{ name: 'next' }],
      paths: { '@/*': ['./*'] }
    },
    include: ['next-env.d.ts', '**/*.ts', '**/*.tsx', '.next/types/**/*.ts'],
    exclude: ['node_modules']
  };
  await fs.writeJson(path.join(OUT_DIR, 'tsconfig.json'), tsconfig, { spaces: 2 });

  // Write tailwind config
  await fs.writeFile(path.join(OUT_DIR, 'tailwind.config.ts'), `import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        purple: { DEFAULT: '#8b5cf6', dark: '#6d28d9', light: '#a78bfa' },
        cyan:   { DEFAULT: '#22d3ee', dark: '#0891b2', light: '#67e8f9' },
        dark:   { DEFAULT: '#0a0a0f', 2: '#12121a', 3: '#1a1a2e' },
      },
      animation: {
        glitch: 'glitch 3s infinite',
        float: 'float var(--duration, 8s) ease-in-out infinite',
        fadeInUp: 'fadeInUp 0.8s ease forwards',
        pulseGlow: 'pulseGlow 3s ease-in-out infinite',
      }
    },
  },
  plugins: [],
}

export default config
`);

  // Write postcss config
  await fs.writeFile(path.join(OUT_DIR, 'postcss.config.mjs'), `const config = {
  plugins: { tailwindcss: {}, autoprefixer: {} },
}
export default config
`);

  // Write next.config
  await fs.writeFile(path.join(OUT_DIR, 'next.config.ts'), `import type { NextConfig } from 'next'
const nextConfig: NextConfig = {
  images: { unoptimized: true }
}
export default nextConfig
`);

  // Write all generated code files (strip markdown fences if Gemini added them)
  for (const [filePath, content] of Object.entries(files)) {
    const fullPath = path.join(OUT_DIR, filePath);
    await fs.ensureDir(path.dirname(fullPath));
    // Strip ```tsx / ```ts / ```javascript fences if present
    const cleaned = content
      .replace(/^```(?:tsx?|javascript|jsx?|ts)?\n?/gm, '')
      .replace(/^```\s*$/gm, '')
      .trim();
    await fs.writeFile(fullPath, cleaned, 'utf8');
    ok(`Written: ${filePath}`);
  }

  // Write a README
  await fs.writeFile(path.join(OUT_DIR, 'README.md'), `# ${SITE_NAME}

Generated by **[StudioKit](https://github.com/MMKPC/studiokit)** on ${new Date().toISOString().split('T')[0]}

## Run

\`\`\`bash
npm install
npm run dev
\`\`\`

Opens at http://localhost:3000

## Stack
- **Gemini 2.0 Flash** — component code generation ([Google AI Studio](https://aistudio.google.com))
- **shadcn/ui** — component primitives ([shadcn.com](https://ui.shadcn.com))
- **21st.dev** — production UI components ([21st.dev](https://21st.dev))
- **Next.js 14** + Tailwind CSS + TypeScript

## Add Real Images
Drop your own assets into \`public/images/\` to replace the CSS gradient placeholders:
- \`hero-bg.png\` — hero section background (1920×1080 recommended)
- \`game-card-1.png\`, \`game-card-2.png\` — showcase card images (800×600)
- \`studio-bg.png\` — about section background

## Source Prompt
\`\`\`
${USER_PROMPT.trim()}
\`\`\`
`);

  // Write a quick-start script
  await fs.writeFile(path.join(OUT_DIR, 'start.ps1'), `cd "${OUT_DIR}"
npm install
npm run dev
`);

  ok(`Project scaffolded at: generated/${SITE_NAME}/`);
  return OUT_DIR;
}

// ─── Main ─────────────────────────────────────────────────────────────────────
async function main() {
  console.log('\n═══════════════════════════════════════════════════');
  console.log('  StudioKit — alpha');
  console.log('  by MMKPC Studios — Matt Mitchell © 2026');
  console.log('═══════════════════════════════════════════════════');
  console.log(`  Site   : ${SITE_NAME}`);
  console.log(`  Model  : ${GEMINI_MODEL}`);
  console.log(`  Output : generated/${SITE_NAME}/`);
  console.log('═══════════════════════════════════════════════════\n');

  if (!GEMINI_API_KEY) {
    err('GEMINI_API_KEY is not set. Copy .env.example to .env and add your key.');
    err('Get a free key at: https://aistudio.google.com/app/apikey');
    process.exit(1);
  }

  const genAI = new GoogleGenerativeAI(GEMINI_API_KEY);

  try {
    // Step 1: Write image placeholders
    const imageResults = await writePlaceholders();

    // Step 2: Generate code
    const files = await generateCode(genAI, imageResults);

    // Step 3: Scaffold project
    const outDir = await scaffoldProject(files, imageResults);

    console.log('\n═══════════════════════════════════════════════════');
    console.log('  ✅ PIPELINE COMPLETE');
    console.log('═══════════════════════════════════════════════════');
    console.log(`  Code files : ${Object.keys(files).length}`);
    console.log(`  Output     : ${outDir}`);
    console.log('\n  Next steps:');
    console.log(`    cd ${outDir}`);
    console.log('    npm install');
    console.log('    npx shadcn@latest init -d');
    console.log('    npx shadcn@latest add "https://21st.dev/r/aceternity/aurora-background"');
    console.log('    npm run dev');
    console.log('\n  Then open: http://localhost:3000');
    console.log('═══════════════════════════════════════════════════\n');

  } catch (e) {
    err(`Pipeline failed: ${e.message}`);
    console.error(e);
    process.exit(1);
  }
}

main();
