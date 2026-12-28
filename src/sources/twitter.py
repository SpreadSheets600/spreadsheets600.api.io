from workers import fetch

# X only sells its own API, so the numbers come from FxTwitter, which is free and needs no key.
BASE = "https://api.fxtwitter.com"

LAST_NUMBERS_KEY = "twitter:last-numbers"


async def fetch_stats(config, cache):

    if not config.twitter_username:
        return None

    response = await fetch(
        f"{BASE}/{config.twitter_username}",
        headers={
            "accept": "application/json",
            "user-agent": "spreadsheets600-api",
        },
    )

    # FxTwitter answers 404 for real accounts now and then, so fall back to the last good numbers.
    if response.status != 200:
        saved = await cache.get(LAST_NUMBERS_KEY)

        if saved:
            return saved

        raise RuntimeError(f"fxtwitter returned {response.status}")

    user = (await response.json())["user"]

    numbers = {
        "followers": user["followers"],
        "following": user["following"],
        "posts": user["tweets"],
    }

    await cache.set(LAST_NUMBERS_KEY, numbers, 60 * 60 * 24 * 365)

    return numbers
