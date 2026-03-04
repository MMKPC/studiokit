# uipro/

This folder is populated automatically when you run `setup.ps1` or `setup.sh`.

The setup script runs:
```
uipro init --ai copilot
```

Which installs the UI UX Pro Max skill files into your workspace so the design intelligence is available to GitHub Copilot and other supported AI assistants.

If setup did not run, you can manually install by running in this directory:
```bash
npm install -g uipro-cli
uipro init --ai copilot
```

For other IDEs:
```bash
uipro init --ai cursor     # Cursor
uipro init --ai claude     # Claude Code
uipro init --ai all        # All supported assistants
```
