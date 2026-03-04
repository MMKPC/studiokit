# =============================================================
# AI UI PIPELINE — Windows Setup Script
# =============================================================
# Run this once after cloning the repo.
# Usage: .\setup.ps1
# =============================================================

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  AI UI Pipeline — Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# --- 1. Check Node.js ---
Write-Host "[1/6] Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "      Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "      ERROR: Node.js not found. Install from https://nodejs.org" -ForegroundColor Red
    exit 1
}

# --- 2. Check Python ---
Write-Host "[2/6] Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "      Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "      ERROR: Python not found. Required by UI UX Pro Max." -ForegroundColor Red
    Write-Host "      Install: winget install Python.Python.3.12" -ForegroundColor Yellow
    exit 1
}

# --- 3. Check gcloud ---
Write-Host "[3/6] Checking gcloud CLI..." -ForegroundColor Yellow
try {
    $gcloudVersion = gcloud --version 2>&1 | Select-Object -First 1
    Write-Host "      gcloud found: $gcloudVersion" -ForegroundColor Green
} catch {
    Write-Host "      WARNING: gcloud not found. Stitch MCP init will install it automatically." -ForegroundColor Yellow
}

# --- 4. Install UI UX Pro Max ---
Write-Host "[4/6] Installing UI UX Pro Max CLI..." -ForegroundColor Yellow
npm install -g uipro-cli
if ($LASTEXITCODE -eq 0) {
    Write-Host "      uipro-cli installed." -ForegroundColor Green
} else {
    Write-Host "      ERROR: Failed to install uipro-cli." -ForegroundColor Red
    exit 1
}

# --- 5. Install UI UX Pro Max skill for GitHub Copilot ---
Write-Host "[5/6] Initializing UI UX Pro Max for GitHub Copilot..." -ForegroundColor Yellow
uipro init --ai copilot
if ($LASTEXITCODE -eq 0) {
    Write-Host "      UI UX Pro Max skill installed." -ForegroundColor Green
} else {
    Write-Host "      WARNING: Could not auto-init. Run manually: uipro init --ai copilot" -ForegroundColor Yellow
}

# --- 6. Set up .env ---
Write-Host "[6/6] Setting up environment file..." -ForegroundColor Yellow
if (-Not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "      .env created from .env.example" -ForegroundColor Green
    Write-Host "      NEXT: Open .env and fill in your API keys." -ForegroundColor Cyan
} else {
    Write-Host "      .env already exists. Skipping." -ForegroundColor Green
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Setup complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "NEXT STEPS:" -ForegroundColor White
Write-Host "  1. Fill in your API keys in .env" -ForegroundColor White
Write-Host "  2. Run: npx @_davideast/stitch-mcp init" -ForegroundColor White
Write-Host "  3. Copy mcp-config/vscode.json content into your .vscode/mcp.json" -ForegroundColor White
Write-Host "  4. Open VS Code and test with: /ui build a SaaS landing page" -ForegroundColor White
Write-Host ""
Write-Host "  See docs/SETUP.md for full walkthrough." -ForegroundColor Gray
Write-Host ""
