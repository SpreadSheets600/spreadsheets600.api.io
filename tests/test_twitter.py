import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

replies = []


class Reply:
    def __init__(self, status, body=None):
        self.status = status
        self.body = body

    async def json(self):
        return self.body


async def fake_fetch(url, headers):
    return replies.pop(0)


sys.modules["workers"] = SimpleNamespace(fetch=fake_fetch)

from cache import Cache
from sources import twitter


def test_a_bad_answer_keeps_the_last_good_numbers():
    config = SimpleNamespace(twitter_username="someone")
    cache = Cache(SimpleNamespace(CACHE=None))
    good = {"user": {"followers": 8, "following": 196, "tweets": 69}}
    replies.extend([Reply(200, good), Reply(404)])

    first = asyncio.run(twitter.fetch_stats(config, cache))
    second = asyncio.run(twitter.fetch_stats(config, cache))

    assert first == second == {"followers": 8, "following": 196, "posts": 69}
