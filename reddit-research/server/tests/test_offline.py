import asyncio
import time

import httpx
import pytest

from reddit_research import reddit, throttle
from reddit_research.reddit import format_post, parse_post_id


@pytest.mark.parametrize("raw,expected", [
    ("https://www.reddit.com/r/ErgoMechKeyboards/comments/1abcxyz/split_keyboard/", "1abcxyz"),
    ("https://old.reddit.com/r/ErgoMechKeyboards/comments/1ABCXYZ/x/abc123/", "1abcxyz"),
    ("https://redd.it/1abcxyz", "1abcxyz"),
    ("t3_1abcxyz", "1abcxyz"),
    ("1abcxyz", "1abcxyz"),
])
def test_parse_post_id(raw, expected):
    assert parse_post_id(raw) == expected


def test_parse_post_id_rejects_garbage():
    with pytest.raises(ValueError):
        parse_post_id("https://example.com/nothing here")


SHARE = "https://www.reddit.com/r/horror/s/Owa9OrzDuY"


@pytest.fixture
def fake_reddit(monkeypatch, tmp_path):
    """Route share-link lookups to a fake Reddit; returns the list of requests seen."""
    monkeypatch.setenv("REDDIT_RESEARCH_HOME", str(tmp_path))
    monkeypatch.setenv("REDDIT_MIN_INTERVAL", "1")
    monkeypatch.setattr(reddit, "_cache", {})
    monkeypatch.setattr(reddit, "wait_turn", lambda *a: None)
    monkeypatch.setattr(reddit, "push_back", lambda *a: None)
    seen = []
    real_client = httpx.AsyncClient

    def install(*responses):
        queue = list(responses)

        def handler(request):
            seen.append(request)
            return queue.pop(0)

        monkeypatch.setattr(reddit.httpx, "AsyncClient",
                            lambda **kw: real_client(transport=httpx.MockTransport(handler), **kw))
        return seen

    return install


def redirect(location):
    return httpx.Response(301, headers={"location": location})


def test_resolves_share_link_to_post_id(fake_reddit):
    seen = fake_reddit(redirect("https://www.reddit.com/r/horror/comments/1xc0p8a/vote/?share_id=x"))
    assert asyncio.run(reddit.resolve_post_id(SHARE)) == "1xc0p8a"
    assert len(seen) == 1
    assert seen[0].headers["user-agent"] == reddit.USER_AGENT


@pytest.mark.parametrize("link", [
    "https://old.reddit.com/r/horror/s/Owa9OrzDuY",
    "reddit.com/r/horror/s/Owa9OrzDuY/",
    "https://www.reddit.com/u/someone/s/Owa9OrzDuY?utm_source=share",
])
def test_recognises_share_link_forms(fake_reddit, link):
    fake_reddit(redirect("/r/horror/comments/1xc0p8a/vote/"))
    assert asyncio.run(reddit.resolve_post_id(link)) == "1xc0p8a"


def test_normal_ids_need_no_request(fake_reddit):
    seen = fake_reddit()
    assert asyncio.run(reddit.resolve_post_id("https://redd.it/1abcxyz")) == "1abcxyz"
    assert asyncio.run(reddit.resolve_post_id("1abcxyz")) == "1abcxyz"
    assert seen == []


def test_share_lookup_is_cached(fake_reddit):
    seen = fake_reddit(redirect("/r/horror/comments/1xc0p8a/vote/"))
    asyncio.run(reddit.resolve_post_id(SHARE))
    asyncio.run(reddit.resolve_post_id(SHARE))
    assert len(seen) == 1


def test_share_lookup_retries_once_on_429(fake_reddit):
    seen = fake_reddit(httpx.Response(429), redirect("/r/horror/comments/1xc0p8a/vote/"))
    assert asyncio.run(reddit.resolve_post_id(SHARE)) == "1xc0p8a"
    assert len(seen) == 2


def test_share_lookup_reports_refusal(fake_reddit):
    fake_reddit(httpx.Response(403))
    with pytest.raises(RuntimeError, match="403"):
        asyncio.run(reddit.resolve_post_id(SHARE))


def test_share_link_to_non_post_is_rejected(fake_reddit):
    fake_reddit(redirect("https://www.reddit.com/r/horror/"))
    with pytest.raises(ValueError, match="share link"):
        asyncio.run(reddit.resolve_post_id(SHARE))


def test_lookalike_host_is_not_treated_as_share_link(fake_reddit):
    seen = fake_reddit()
    with pytest.raises(ValueError):
        asyncio.run(reddit.resolve_post_id("https://notreddit.com/r/horror/s/Owa9OrzDuY"))
    assert seen == []


def test_throttle_spaces_requests(tmp_path, monkeypatch):
    monkeypatch.setenv("REDDIT_RESEARCH_HOME", str(tmp_path))
    throttle.wait_turn(1.0)
    start = time.time()
    throttle.wait_turn(1.0)
    assert time.time() - start >= 0.9


def test_push_back_delays_next_request(tmp_path, monkeypatch):
    monkeypatch.setenv("REDDIT_RESEARCH_HOME", str(tmp_path))
    throttle.push_back(1.5)
    start = time.time()
    throttle.wait_turn(1.0)
    assert time.time() - start >= 2.0


def test_format_post_indents_replies():
    post = {
        "title": "T", "subreddit": "ErgoMechKeyboards", "author": "a", "created": "2026-01-01", "score": 5,
        "upvote_ratio": 0.9, "num_comments": 2, "url": "https://www.reddit.com/x", "link": None,
        "body": "", "comments_fetched": 2, "comments_not_loaded": 0,
        "comments": [
            {"author": "b", "is_op": False, "score": 3, "created": "2026-01-02", "depth": 0, "body": "top"},
            {"author": "a", "is_op": True, "score": 1, "created": "2026-01-03", "depth": 1, "body": "reply"},
        ],
    }
    text = format_post(post)
    assert "- u/b · 3 pts" in text
    assert "  - u/a [OP]" in text
