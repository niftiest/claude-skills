"""Throttled, cached, read-only access to Reddit via redditwarp.

Works anonymously (no account or API key). If REDDIT_CLIENT_ID,
REDDIT_CLIENT_SECRET and REDDIT_REFRESH_TOKEN are set, they are used instead.
"""
from __future__ import annotations

import asyncio
import os
import re
import time
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable

import httpx
from redditwarp.ASYNC import Client
from redditwarp.http.exceptions import StatusCodeException

import logging

from . import __version__
from .throttle import push_back, wait_turn

USER_AGENT = f"RedditResearch/{__version__} (read-only research tool)"
CACHE_TTL = float(os.environ.get("REDDIT_CACHE_TTL", "900"))
MAX_LIMIT = 100  # one listing page = one request

logging.getLogger("httpx").setLevel(logging.WARNING)

_client: Client | None = None
_cache: dict[tuple, tuple[float, Any]] = {}


def client() -> Client:
    global _client
    if _client is None:
        creds = [os.environ.get(k) for k in ("REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "REDDIT_REFRESH_TOKEN")]
        c = Client(*[c for c in creds if c])
        c.set_user_agent(USER_AGENT)
        _client = c
    return _client


async def _call(key: tuple, fn: Callable[[], Awaitable[Any]]) -> Any:
    """Run one Reddit operation behind the shared throttle, with caching and one 429 retry."""
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_TTL:
        return hit[1]
    for attempt in range(2):
        await asyncio.to_thread(wait_turn)
        try:
            result = await fn()
        except StatusCodeException as e:
            code = getattr(e, "status_code", None)
            if code == 429 and attempt == 0:
                push_back(60)
                continue
            raise RuntimeError(f"Reddit returned HTTP {code} for {key[0]}") from e
        _cache[key] = (time.time(), result)
        return result
    raise RuntimeError(f"Reddit rate-limited {key[0]} twice; try again in a few minutes")


# ---------- helpers ----------

_ID_PATTERNS = [
    re.compile(r"/comments/([a-z0-9]+)", re.I),
    re.compile(r"redd\.it/([a-z0-9]+)", re.I),
    re.compile(r"^t3_([a-z0-9]+)$", re.I),
    re.compile(r"^([a-z0-9]{4,10})$", re.I),
]


def parse_post_id(post: str) -> str:
    post = post.strip()
    for p in _ID_PATTERNS:
        m = p.search(post)
        if m:
            return m.group(1).lower()
    raise ValueError(f"Can't find a Reddit post id in {post!r}")


_SHARE_LINK = re.compile(
    r"^(?:https?://)?(?:[a-z0-9-]+\.)?reddit\.com/((?:r|u|user)/[^/?#]+/s/[a-z0-9]+)/?(?:[?#].*)?$", re.I)


async def _share_redirect(path: str) -> str:
    """Read where a share link points without following it. One request to Reddit."""
    url = f"https://www.reddit.com/{path}"
    try:
        async with httpx.AsyncClient(follow_redirects=False, timeout=30,
                                     headers={"User-Agent": USER_AGENT}) as http:
            resp = await http.get(url)
    except httpx.HTTPError as e:
        raise RuntimeError(f"Couldn't reach Reddit to resolve share link {url}: {e}") from e
    if resp.status_code >= 400:
        raise StatusCodeException(status_code=resp.status_code)
    return resp.headers.get("location", "")


async def resolve_post_id(post: str) -> str:
    """Post id for anything parse_post_id takes, plus reddit.com/r/<sub>/s/<code> share links."""
    post = post.strip()
    m = _SHARE_LINK.match(post)
    if not m:
        return parse_post_id(post)
    path = m.group(1)
    target = await _call(("share", path), lambda: _share_redirect(path))
    if "/comments/" not in target:
        raise ValueError(f"Reddit share link {post!r} doesn't point to a post (got {target!r})")
    return parse_post_id(target)


def _date(ts: float | int | None) -> str:
    if not ts:
        return ""
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")


def _sub_name(obj) -> str:
    sub = getattr(obj, "subreddit", None)
    return getattr(sub, "name", "") or ""


def _post_dict(s, body_chars: int | None = None) -> dict:
    body = getattr(s, "body", "") or ""
    if body_chars is not None and len(body) > body_chars:
        body = body[:body_chars].rstrip() + " …"
    return {
        "id": s.id36,
        "subreddit": _sub_name(s),
        "title": s.title,
        "author": s.author_display_name or "[deleted]",
        "score": s.score,
        "upvote_ratio": getattr(s, "upvote_ratio", None),
        "num_comments": s.comment_count,
        "created": _date(s.created_ut),
        "url": "https://www.reddit.com" + s.permalink_path,
        "link": getattr(s, "link", None),
        "body": body,
    }


def _comment_dict(c, depth: int) -> dict:
    return {
        "id": c.id36,
        "author": c.author_display_name or "[deleted]",
        "is_op": bool(getattr(c, "is_submitter", False)),
        "score": None if getattr(c, "score_hidden", False) else c.score,
        "created": _date(c.created_ut),
        "edited": bool(getattr(c, "is_edited", False)),
        "depth": depth,
        "body": c.body,
    }


# ---------- operations ----------

SEARCH_SORTS = {"relevance", "hot", "top", "new", "comments"}
TIMES = {"hour", "day", "week", "month", "year", "all"}


async def search(query: str, subreddit: str = "all", sort: str = "relevance",
                 time_filter: str = "all", limit: int = 25) -> list[dict]:
    sort = sort if sort in SEARCH_SORTS else "relevance"
    time_filter = time_filter if time_filter in TIMES else "all"
    limit = max(1, min(int(limit), MAX_LIMIT))
    sr = (subreddit or "all").removeprefix("r/")

    async def run():
        return [_post_dict(s, 400) async for s in
                client().p.submission.search(sr, query, limit, sort=sort, time=time_filter)]
    return await _call(("search", query, sr, sort, time_filter, limit), run)


async def subreddit_posts(subreddit: str, listing: str = "hot", time_filter: str = "all",
                          limit: int = 25) -> list[dict]:
    sr = subreddit.removeprefix("r/")
    limit = max(1, min(int(limit), MAX_LIMIT))
    pull = client().p.subreddit.pull
    if listing == "top":
        it = lambda: pull.top(sr, limit, time=time_filter if time_filter in TIMES else "all")
    elif listing in ("new", "rising", "controversial", "hot"):
        it = lambda: getattr(pull, listing)(sr, limit)
    else:
        raise ValueError("listing must be hot, new, top, rising or controversial")

    async def run():
        return [_post_dict(s, 400) async for s in it()]
    return await _call(("listing", sr, listing, time_filter, limit), run)


async def get_post(post: str, comment_sort: str = "top", comment_limit: int = 200,
                   depth: int = 8, expand_more: int = 3) -> dict:
    """Fetch a post and its comment tree.

    expand_more = how many extra requests may be spent loading collapsed
    "load more comments" stubs (each loads up to 100 comments).
    """
    pid = await resolve_post_id(post)
    comment_sort = comment_sort if comment_sort in {"confidence", "top", "new", "controversial", "old", "qa"} else "top"
    c = client()

    tree = await _call(("tree", pid, comment_sort, comment_limit, depth),
                       lambda: c.p.comment_tree.fetch(pid, sort=comment_sort, limit=comment_limit, depth=depth))

    comments: list[dict] = []
    pending: list[tuple[Any, int, int]] = []  # (more stub, depth, insert index)

    def walk(nodes, d):
        for node in nodes:
            comments.append(_comment_dict(node.value, d))
            walk(node.children, d + 1)
            if node.more is not None and getattr(node.more, "child_id36s", None):
                pending.append((node.more, d + 1, len(comments)))

    walk(tree.children, 0)
    if tree.more is not None and getattr(tree.more, "child_id36s", None):
        pending.append((tree.more, 0, len(comments)))

    used = 0
    unexpanded = 0
    # Expand the biggest stubs first, inserting results where they belong.
    pending.sort(key=lambda p: getattr(p[0], "count", 0), reverse=True)
    inserts: list[tuple[int, list[dict]]] = []
    for more, d, at in pending:
        ids = list(more.child_id36s)
        if used >= expand_more:
            unexpanded += getattr(more, "count", len(ids)) or len(ids)
            continue
        used += 1
        node = await _call(("more", pid, tuple(ids[:100]), comment_sort),
                           lambda ids=ids: c.p.comment_tree.more_children(pid, ids[:100], sort=comment_sort))
        block: list[dict] = []

        def walk2(nodes, dd):
            for n in nodes:
                block.append(_comment_dict(n.value, dd))
                walk2(n.children, dd + 1)
        walk2(node.children, d)
        if len(ids) > 100:
            unexpanded += len(ids) - 100
        inserts.append((at, block))
    for at, block in sorted(inserts, key=lambda x: x[0], reverse=True):
        comments[at:at] = block

    out = _post_dict(tree.value)
    out["comments"] = comments
    out["comments_fetched"] = len(comments)
    out["comments_not_loaded"] = unexpanded
    return out


async def find_subreddits(query: str, limit: int = 15) -> list[str]:
    limit = max(1, min(int(limit), MAX_LIMIT))

    async def run():
        names = await client().p.subreddit.search_names(query)
        return list(names)[:limit]
    return await _call(("subs", query, limit), run)


# ---------- text formatting (compact, LLM-friendly) ----------

def format_posts(posts: list[dict]) -> str:
    if not posts:
        return "No results."
    lines = []
    for i, p in enumerate(posts, 1):
        lines.append(f"{i}. [{p['id']}] r/{p['subreddit']} · {p['created']} · {p['score']} pts · "
                     f"{p['num_comments']} comments\n   {p['title']}\n   {p['url']}")
        if p["body"]:
            lines.append("   " + p["body"].replace("\n", " ")[:300])
    return "\n".join(lines)


def format_post(p: dict) -> str:
    head = (f"# {p['title']}\nr/{p['subreddit']} · u/{p['author']} · {p['created']} · {p['score']} pts "
            f"({p['upvote_ratio']}) · {p['num_comments']} comments\n{p['url']}\n")
    if p.get("link") and "reddit.com" not in (p["link"] or ""):
        head += f"Link: {p['link']}\n"
    if p["body"]:
        head += "\n" + p["body"] + "\n"
    lines = [head, f"## Comments ({p['comments_fetched']} loaded"
                   + (f", ~{p['comments_not_loaded']} not loaded" if p["comments_not_loaded"] else "") + ")"]
    for c in p["comments"]:
        pad = "  " * c["depth"]
        tag = " [OP]" if c["is_op"] else ""
        score = "?" if c["score"] is None else c["score"]
        body = c["body"].replace("\n", "\n" + pad + "  ")
        lines.append(f"{pad}- u/{c['author']}{tag} · {score} pts · {c['created']}\n{pad}  {body}")
    return "\n".join(lines)
