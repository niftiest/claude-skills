# claude-skills

Add-ons I use with [Claude Code](https://claude.com/claude-code), packaged so Claude can install them itself.

| Skill | What it does |
|---|---|
| [humanizer](humanizer/) | By Siqi Chen: a copy of [blader/humanizer](https://github.com/blader/humanizer) 3.1.0, with a guide for loading it into `CLAUDE.md`. Rules for removing AI writing patterns, based on Wikipedia's "Signs of AI writing". Loaded into `CLAUDE.md` so they apply to everything Claude writes, and available as `/humanizer` to rewrite a specific text. |
| [deeper-not-bigger](deeper-not-bigger/) | `/deeper-not-bigger` reworks a task the way a top practitioner would: the rawest material, real methods, and an outside check, without growing the scope. Based on Felix Rieseberg's depth meta-prompt. |
| [reddit-research](reddit-research/) | A read-only Reddit MCP server and CLI (search, posts, full comment trees) with a throttle shared across every process, plus the rules Claude follows when using it. No Reddit account needed. Reddit has [announced](https://www.reddit.com/r/redditdev/comments/1wubcvf/moving_data_api_apps_to_the_developer_platform/) that it will start closing API access on January 12, 2027 and end it in March 2027, so expect this to stop working then. |

## Install

Open Claude Code and say:

> Read https://github.com/niftiest/claude-skills/blob/main/INSTALL.md and install humanizer, deeper-not-bigger and reddit-research.

Name only the ones you want. Each skill folder has its own `INSTALL.md` with the exact steps, and `zips/` has a zip per skill if you'd rather download one.

To rebuild the zips after editing a skill: `python make_zips.py`.

## Plugin marketplace

This repo is also a Claude Code plugin marketplace, the one behind Delegatto's Recommended tab. To add it yourself:

```
claude plugin marketplace add niftiest/claude-skills
claude plugin install <name>@delegatto
```

| Plugin | Made by | Installs from |
|---|---|---|
| deeper-not-bigger | Delegatto Developer | this repo |
| playwright-cli | Microsoft | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) |
| youtube-transcript | Michal Parkola | [michalparkola/tapestry-skills](https://github.com/michalparkola/tapestry-skills) |
| remotion | Remotion | [remotion-dev/skills](https://github.com/remotion-dev/skills) |
| selenium | TestMu AI (LambdaTest) | [LambdaTest/agent-skills](https://github.com/LambdaTest/agent-skills) |

The plugins from other makers are pinned to a commit in `.claude-plugin/marketplace.json`.

## License

MIT, see [LICENSE](LICENSE), except humanizer, which is copyright Siqi Chen under its own [MIT license](humanizer/LICENSE). The humanizer patterns draw on Wikipedia's ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), and deeper-not-bigger paraphrases [Felix Rieseberg's depth meta-prompt](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/).
