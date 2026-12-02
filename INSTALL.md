# Installing these skills (instructions for Claude)

You are Claude Code, and the user wants one or more of the skills in this repo installed. Ask which ones if they didn't say, then follow each one's own guide:

| Skill | Guide | What it changes |
|---|---|---|
| humanizer | [humanizer/INSTALL.md](humanizer/INSTALL.md) | `~/.claude/skills/humanizer/`, a section in `~/.claude/CLAUDE.md` |
| deeper-not-bigger | [deeper-not-bigger/INSTALL.md](deeper-not-bigger/INSTALL.md) | `~/.claude/skills/deeper-not-bigger/` |
| reddit-research | [reddit-research/INSTALL.md](reddit-research/INSTALL.md) | an install folder with a Python venv, a user-scope MCP server, a section in `~/.claude/CLAUDE.md` |

Get the files first. Either clone the repo (`git clone https://github.com/niftiest/claude-skills`) or download one skill's zip from `zips/` and unpack it into its own new folder. Each zip holds that skill's folder with its `INSTALL.md`.

General rules for every install:
- Don't overwrite an existing skill, `CLAUDE.md` section or MCP server with the same name without showing the user the difference and asking.
- Append to `~/.claude/CLAUDE.md`; never rewrite or reorder what's already there.
- When you're done, list every file you created or changed, and say that the changes take effect in new Claude Code sessions.
