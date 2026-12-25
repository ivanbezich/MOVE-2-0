# `notebooklm` — One-Time Setup & MCP Registration

Read this file **only** when `nlm` is missing, broken, or not yet registered as an MCP server in the current harness. Do **not** reinstall on normal skill invocations.

- **Upstream repository:** `https://github.com/jacob-bd/gemini-notebook-mcp-cli` (MIT)
- **PyPI package:** `notebooklm-mcp-cli`
- **Binaries provided:** `nlm` (CLI) and `notebooklm-mcp` (stdio MCP server)

> **Why not vendor or clone inside `C:\src\move\`?**
> MOVE enforces zero nested `.git` directories (Law 3) and keeps `tier-0-public` governance lean. Also, NotebookLM requires live internet access to Google's servers, and cloning alone does not bundle Python dependencies. If you want a local source backup, clone as an **independent sibling repo** under `<SRC_ROOT>` (Option B below).

## Option A — Persistent Package Install (Recommended)

Install into a **persistent** user environment — **never** inside an ephemeral harness venv that gets rotated on updates.

```powershell
# Preferred if uv is installed (isolated persistent tool env)
uv tool install notebooklm-mcp-cli

# Fallback using system/user Python
py -3 -m pip install --upgrade notebooklm-mcp-cli   # Windows
python3 -m pip install --upgrade notebooklm-mcp-cli # macOS/Linux
```

On Windows, if `nlm` is not on `PATH` after `pip` install, check:
- `%LOCALAPPDATA%\Python\pythoncore-3.x-64\Scripts\nlm.exe`
- `%APPDATA%\Python\Python3x\Scripts\nlm.exe`

Add that `Scripts\` folder to your user `PATH` so Antigravity, Hermes, Codex, and future harnesses all resolve `nlm` and `notebooklm-mcp` directly.

## Option B — Optional Sibling Repo Clone

For pinning or keeping a local copy of upstream source outside `C:\src\move\`:

```powershell
git clone https://github.com/jacob-bd/gemini-notebook-mcp-cli.git <SRC_ROOT>/gemini-notebook-mcp-cli
cd <SRC_ROOT>/gemini-notebook-mcp-cli
uv tool install .   # or: py -3 -m pip install -e .
```

## Generic MCP Server Registration

Any MCP-capable harness (Antigravity, Hermes, Codex, etc.) can register the stdio server:

```json
{
  "mcpServers": {
    "notebooklm": {
      "command": "notebooklm-mcp",
      "args": []
    }
  }
}
```

Use the full path to `notebooklm-mcp` / `notebooklm-mcp.exe` if its `Scripts/` directory is not on `PATH`.

You can also inspect built-in upstream helpers:
- `nlm doctor` — diagnose installation, auth, and configuration
- `nlm setup --help` — configure MCP server for supported AI tools
- `nlm --ai` — print AI-friendly CLI documentation

## First-Time Authentication (Human-Gated)

```powershell
nlm login
nlm notebook list
```

Credentials are stored locally under `~/.notebooklm-mcp-cli/profiles/<profile>/` (encrypted via OS keyring on Windows). Never commit, copy, or log files inside that directory.
