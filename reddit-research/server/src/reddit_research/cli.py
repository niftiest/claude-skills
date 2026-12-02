"""Command-line access to the same tools, for agents or scripts without MCP.

Examples:
  reddit-research search "split keyboard" --sub ErgoMechKeyboards --limit 20
  reddit-research post https://www.reddit.com/r/ErgoMechKeyboards/comments/1abcxyz/ --json
  reddit-research list ErgoMechKeyboards --listing top --time year
  reddit-research subs keyboards
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys

from . import reddit


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="reddit-research", description="Read-only Reddit research")
    sp = ap.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("search", help="search posts")
    s.add_argument("query")
    s.add_argument("--sub", default="all")
    s.add_argument("--sort", default="relevance")
    s.add_argument("--time", default="all")
    s.add_argument("--limit", type=int, default=25)

    p = sp.add_parser("post", help="post + comment tree")
    p.add_argument("post")
    p.add_argument("--sort", default="top")
    p.add_argument("--limit", type=int, default=200)
    p.add_argument("--depth", type=int, default=8)
    p.add_argument("--more", type=int, default=3, help="extra requests for collapsed comments")

    l = sp.add_parser("list", help="subreddit listing")
    l.add_argument("subreddit")
    l.add_argument("--listing", default="hot")
    l.add_argument("--time", default="all")
    l.add_argument("--limit", type=int, default=25)

    f = sp.add_parser("subs", help="find subreddits")
    f.add_argument("query")
    f.add_argument("--limit", type=int, default=15)

    for sub in (s, p, l, f):
        sub.add_argument("--json", action="store_true", help="raw JSON output")

    a = ap.parse_args(argv)

    def out(data, text: str) -> str:
        return json.dumps(data, ensure_ascii=False, indent=2) if a.json else text

    async def run() -> str:
        if a.cmd == "search":
            posts = await reddit.search(a.query, a.sub, a.sort, a.time, a.limit)
            return out(posts, reddit.format_posts(posts))
        if a.cmd == "post":
            post = await reddit.get_post(a.post, a.sort, a.limit, a.depth, a.more)
            return out(post, reddit.format_post(post))
        if a.cmd == "list":
            posts = await reddit.subreddit_posts(a.subreddit, a.listing, a.time, a.limit)
            return out(posts, reddit.format_posts(posts))
        names = await reddit.find_subreddits(a.query, a.limit)
        return out(names, "\n".join(f"r/{n}" for n in names))

    try:
        text = asyncio.run(run())
    except Exception as e:  # surface a clean message to callers
        print(f"error: {e}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
