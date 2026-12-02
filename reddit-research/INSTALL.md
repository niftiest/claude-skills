# Installing reddit-research (instructions for Claude)

You are Claude Code, installing this tool for the user. It isn't a `SKILL.md` skill. It's a small Python MCP server plus a CLI with the same four tools, registered for every Claude Code session, and a section in the user's global `CLAUDE.md` with the rules for using it.

Requires Python 3.11 or newer and the `claude` CLI on PATH.

## Steps

1. **Pick the install folder.** Ask the user where they keep tools; if they have no preference, use `~/.claude/tools/reddit-research`. Call it `<INSTALL_DIR>`. Copy the contents of this folder's `server/` into it (`pyproject.toml`, `README.md`, `src/`, `tests/`).

2. **Make a virtual environment and install** (run inside `<INSTALL_DIR>`):
   - Windows: `python -m venv .venv` then `.venv\Scripts\python -m pip install -e ".[dev]"`
   - macOS/Linux: `python3 -m venv .venv` then `.venv/bin/python -m pip install -e ".[dev]"`

   From here on, `<PYTHON>` means the venv's interpreter as a full path: `<INSTALL_DIR>\.venv\Scripts\python.exe` on Windows, `<INSTALL_DIR>/.venv/bin/python` elsewhere.

3. **Run the offline tests:** `<PYTHON> -m pytest -q`. They make no network calls. Stop and report if any fail.

4. **Register the MCP server at user scope** so every project gets it:
   ```
   claude mcp add --scope user reddit-research -- <PYTHON> -m reddit_research.server
   ```
   If `claude mcp list` already shows a `reddit-research` server, ask the user before replacing it (`claude mcp remove --scope user reddit-research` first).

5. **Add the usage rules to `~/.claude/CLAUDE.md`** (create the file if missing). Take `CLAUDE-snippet.md` from this folder, replace `<PYTHON>` and `<INSTALL_DIR>` with the real full paths, and append it as its own section. Keep the rules text as written. Skip this step if the file already has a `## Reddit Research` section.

6. **Smoke test, one request only:** `<PYTHON> -m reddit_research subs keyboards`. It should print a short list of subreddits. If Reddit answers 403 or 429, tell the user and stop; don't retry in a loop.

7. Tell the user it's installed, and that the `reddit_*` tools appear in new Claude Code sessions (or after `/mcp` reconnects).

## Optional settings

Environment variables, documented in `server/README.md`: `REDDIT_MIN_INTERVAL` (seconds between requests across all processes, default 3; don't set it below 2), `REDDIT_CACHE_TTL`, `REDDIT_RESEARCH_HOME`, and optional Reddit OAuth credentials. To pass one to the MCP server, add `-e NAME=value` to the `claude mcp add` command. Never write OAuth credentials into `CLAUDE.md` or any file in a repo.
