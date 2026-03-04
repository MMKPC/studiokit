# Setup Guide

## Prerequisites

Before running setup, make sure you have:

- [ ] Node.js 18+ — [nodejs.org](https://nodejs.org)
- [ ] Python 3.x — [python.org](https://python.org) (Windows: `winget install Python.Python.3.12`)
- [ ] Google Cloud account — [console.cloud.google.com](https://console.cloud.google.com)
- [ ] gcloud CLI — installed automatically by Stitch MCP init if missing

---

## Step 1 — Clone the Repo

```bash
git clone https://github.com/MMKPC/studiokit.git
cd studiokit
```

---

## Step 2 — Run Setup

**Windows:**
```powershell
.\setup.ps1
```

**Mac/Linux:**
```bash
chmod +x setup.sh && ./setup.sh
```

This installs `uipro-cli` and initializes the UI UX Pro Max skill for your IDE.

---

## Step 3 — Fill in Your Keys

```bash
cp .env.example .env
```

Open `.env` and fill in your API keys. See `docs/KEYS_NEEDED.md` for where to get each one.

---

## Step 4 — Authenticate Stitch MCP

```bash
npx @_davideast/stitch-mcp init
```

Follow the wizard. It will:
- Install gcloud if needed
- Authenticate with your Google account
- Link your GCP project
- Enable the Stitch API
- Generate your MCP config

---

## Step 5 — Wire MCP into Your IDE

**VS Code:**

Copy the contents of `mcp-config/vscode.json` into `.vscode/mcp.json` in your project.

Or add to your VS Code User Settings (JSON):
```json
{
  "mcp": { ... paste contents of mcp-config/vscode.json here ... }
}
```

**Cursor:**

Add `mcp-config/cursor.json` contents to `~/.cursor/mcp.json`

**Claude Code:**

Add `mcp-config/claude.json` contents to `~/.claude/mcp.json`

---

## Step 6 — Test the Pipeline

Open your IDE and run the test prompt:

```
/ui-ux-pro-max Build a SaaS dashboard for a fintech analytics platform. Dark mode, glassmorphism cards, real-time data visualizations. Use Next.js and Tailwind.
```

Expected output: A complete, production-ready UI with proper design system, correct components, and deployable code.

Or run the automated test:
```bash
npm run test-pipeline
```

---

## Verify Everything is Working

```bash
npx @_davideast/stitch-mcp doctor --verbose
```

This checks gcloud auth, Stitch API access, and MCP config health.

---

## Troubleshooting

See `docs/KEYS_NEEDED.md` if keys are missing.

For Stitch auth issues:
```bash
npx @_davideast/stitch-mcp logout --force
npx @_davideast/stitch-mcp init
```

For UI UX Pro Max issues:
```bash
uipro update
uipro init --ai copilot
```
