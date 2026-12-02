# reddit-research

Read-only Reddit research for Claude agents: an MCP server and a CLI with the same tools.

- No account or API key needed. It uses Reddit's public data API anonymously through [redditwarp](https://github.com/Pyprohly/redditwarp). There's no browser, so there are no "Prove your humanity" pages.
- Full comment trees. It can also load collapsed "more comments" stubs.
- One throttle is shared by every process on the machine, set with `REDDIT_MIN_INTERVAL` (default 3 s). Several agents running at once still send at most one request per interval in total.
- Retries once on HTTP 429, after backing everyone off by 60 s. Results are cached in memory for 15 minutes per process.

## Tools

| MCP tool | CLI | What it does |
|---|---|---|
| `reddit_search` | `search QUERY [--sub S] [--sort relevance\|top\|new\|hot\|comments] [--time all\|year\|month\|week\|day\|hour] [--limit N]` | Searches posts, site-wide or in one subreddit |
| `reddit_get_post` | `post URL_OR_ID [--sort top] [--limit 200] [--depth 8] [--more 3]` | Returns the post plus its comment tree, indented with scores and dates |
| `reddit_subreddit_posts` | `list SUB [--listing hot\|new\|top\|rising\|controversial] [--time ...]` | Lists posts in a subreddit |
| `reddit_find_subreddits` | `subs QUERY` | Finds subreddits on a topic |

Add `--json` to any CLI command to get raw structured output. `reddit_get_post` and `post` accept share links (`reddit.com/r/<sub>/s/<code>`) as they are; each lookup costs one throttled request.

## Setup

See [../INSTALL.md](../INSTALL.md). In short: make a venv here, `pip install -e ".[dev]"`, run `pytest -q` (offline), then register the server with `claude mcp add --scope user`.

## Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `REDDIT_MIN_INTERVAL` | `3` | Minimum seconds between requests across all processes. Values below 1 are raised to 1. |
| `REDDIT_CACHE_TTL` | `900` | Per-process cache lifetime, in seconds |
| `REDDIT_RESEARCH_HOME` | `%LOCALAPPDATA%\RedditResearch` on Windows, `~/.cache/reddit-research` elsewhere | Where the throttle lock and timestamp files live |
| `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` / `REDDIT_REFRESH_TOKEN` | unset | Optional OAuth credentials, for higher rate limits |

## Fallback

If Reddit ever blocks anonymous API access, use a headful Playwright reader (`channel="chrome"`, persistent profile). The Claude-in-Chrome extension blocks reddit.com, so it can't stand in.
- Read one page at a time, about 10 to 16 s apart, never in parallel.
- If a "Prove your humanity" page appears, stop, bring the visible browser window forward, and ask the human to solve it.
- Never use bot-detection evasion flags.
- Use rendered `www.reddit.com` pages. old.reddit needs a login, and the `.json` endpoints return 403 in the browser.

The API path is also more complete: on the same thread it returned 35 comments where a Playwright scrape got 23.

## Why the rules are strict

A four-way parallel browser scrape once triggered Reddit's challenge page and got blocked. Hence one request at a time, a shared throttle, and a human solving any challenge instead of the agent working around it.
