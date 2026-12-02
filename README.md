# claude-skills

Three add-ons I use with [Claude Code](https://claude.com/claude-code), packaged so Claude can install them itself.

| Skill | What it does |
|---|---|
| [humanizer](humanizer/) | Rules for removing AI writing patterns, based on Wikipedia's "Signs of AI writing". Loaded into `CLAUDE.md` so they apply to everything Claude writes, and available as `/humanizer` to rewrite a specific text. |
| [deeper-not-bigger](deeper-not-bigger/) | `/deeper-not-bigger` reworks a task the way a top practitioner would: the rawest material, real methods, and an outside check, without growing the scope. Based on Felix Rieseberg's depth meta-prompt. |
| [reddit-research](reddit-research/) | A read-only Reddit MCP server and CLI (search, posts, full comment trees) with a throttle shared across every process, plus the rules Claude follows when using it. No Reddit account needed. |

## Install

Open Claude Code and say:

> Read https://github.com/niftiest/claude-skills/blob/main/INSTALL.md and install humanizer, deeper-not-bigger and reddit-research.

Name only the ones you want. Each skill folder has its own `INSTALL.md` with the exact steps, and `zips/` has a zip per skill if you'd rather download one.

To rebuild the zips after editing a skill: `python make_zips.py`.

## License

MIT, see [LICENSE](LICENSE). The humanizer patterns draw on Wikipedia's ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), and deeper-not-bigger paraphrases [Felix Rieseberg's depth meta-prompt](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/).
