#!/bin/bash
# =============================================================
# AI UI PIPELINE — Mac/Linux Setup Script
# =============================================================
# Run this once after cloning the repo.
# Usage: chmod +x setup.sh && ./setup.sh
# =============================================================

set -e

echo ""
echo "=========================================="
echo "  AI UI Pipeline — Setup"
echo "=========================================="
echo ""

# --- 1. Check Node.js ---
echo "[1/6] Checking Node.js..."
if command -v node &>/dev/null; then
    echo "      Node.js found: $(node --version)"
else
    echo "      ERROR: Node.js not found. Install from https://nodejs.org"
    exit 1
fi

# --- 2. Check Python ---
echo "[2/6] Checking Python..."
if command -v python3 &>/dev/null; then
    echo "      Python found: $(python3 --version)"
else
    echo "      ERROR: Python3 not found. Required by UI UX Pro Max."
    echo "      macOS:  brew install python3"
    echo "      Ubuntu: sudo apt install python3"
    exit 1
fi

# --- 3. Check gcloud ---
echo "[3/6] Checking gcloud CLI..."
if command -v gcloud &>/dev/null; then
    echo "      gcloud found: $(gcloud --version | head -1)"
else
    echo "      WARNING: gcloud not found. Stitch MCP init will install it automatically."
fi

# --- 4. Install UI UX Pro Max ---
echo "[4/6] Installing UI UX Pro Max CLI..."
npm install -g uipro-cli
echo "      uipro-cli installed."

# --- 5. Install UI UX Pro Max skill ---
echo "[5/6] Initializing UI UX Pro Max for GitHub Copilot..."
uipro init --ai copilot || echo "      WARNING: Run manually: uipro init --ai copilot"

# --- 6. Set up .env ---
echo "[6/6] Setting up environment file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "      .env created from .env.example"
    echo "      NEXT: Open .env and fill in your API keys."
else
    echo "      .env already exists. Skipping."
fi

echo ""
echo "=========================================="
echo "  Setup complete!"
echo "=========================================="
echo ""
echo "NEXT STEPS:"
echo "  1. Fill in your API keys in .env"
echo "  2. Run: npx @_davideast/stitch-mcp init"
echo "  3. Copy mcp-config/vscode.json into your .vscode/mcp.json"
echo "  4. Open VS Code and test with: /ui build a SaaS landing page"
echo ""
echo "  See docs/SETUP.md for full walkthrough."
echo ""
