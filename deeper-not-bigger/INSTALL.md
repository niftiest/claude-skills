# Installing deeper-not-bigger (instructions for Claude)

You are Claude Code, installing this skill for the user. It's a plain user skill: no `CLAUDE.md` entry, no settings. The user calls it with `/deeper-not-bigger`, or asks for a deeper or expert-level version of a task. Its own rules say not to fire it on your own judgment.

## Steps

1. Find the Claude home folder: `~/.claude` (on Windows, `%USERPROFILE%\.claude`). Create `~/.claude/skills/deeper-not-bigger/` if it doesn't exist.
2. If `~/.claude/skills/deeper-not-bigger/SKILL.md` already exists, show the user how it differs from this one and ask before overwriting it.
3. Copy `SKILL.md` from this folder to `~/.claude/skills/deeper-not-bigger/SKILL.md`. Copy only `SKILL.md`.
4. Tell the user it's installed and shows up as `/deeper-not-bigger` in new Claude Code sessions.
