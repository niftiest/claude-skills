# Installing humanizer (instructions for Claude)

You are Claude Code, installing this skill for the user. It is used two ways, and both are part of the install:

1. As a skill the user can call with `/humanizer` to rewrite a piece of text.
2. As standing writing rules: the user's global `CLAUDE.md` imports `SKILL.md`, so its patterns shape everything you write, while its step-by-step editing procedure only runs when asked.

## Steps

1. Find the Claude home folder: `~/.claude` (on Windows, `%USERPROFILE%\.claude`). Create `~/.claude/skills/humanizer/` if it doesn't exist.
2. If `~/.claude/skills/humanizer/SKILL.md` already exists, show the user how it differs from this one and ask before overwriting it.
3. Copy `SKILL.md` from this folder to `~/.claude/skills/humanizer/SKILL.md`. Copy only `SKILL.md`; this file and `CLAUDE-snippet.md` stay out of the skill folder.
4. Open `~/.claude/CLAUDE.md` (create it if missing). If it already has a `## Humanizer` section or an `@~/.claude/skills/humanizer/SKILL.md` line, leave it alone. Otherwise append the contents of `CLAUDE-snippet.md` from this folder, exactly as written, as its own section.
5. Tell the user it's installed and that it takes effect in new Claude Code sessions: `/humanizer` appears in the skill list, and the writing rules load with `CLAUDE.md`.

## Check

In a new session, `/humanizer` should be listed, and the `CLAUDE.md` import should show the humanizer text in the session's loaded instructions. The `@` import path must stay `@~/.claude/skills/humanizer/SKILL.md`; Claude Code resolves `~` on every platform.
