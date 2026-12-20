import base64

from workers import fetch

BASE = "https://wakatime.com/api/v1"


def _headers(config):
    if config.wakatime_token:
        return {"authorization": f"Bearer {config.wakatime_token}"}

    encoded = base64.b64encode(config.wakatime_api_key.encode()).decode()
    return {"authorization": f"Basic {encoded}"}


def _week_totals(days, key):
    totals = {}

    for day in days:
        for item in day.get(key) or []:
            name = item.get("name", "Other")
            totals[name] = totals.get(name, 0) + item.get("total_seconds", 0)

    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return [{"name": name, "seconds": seconds} for name, seconds in ranked[:5]]


async def fetch_stats(config):
    if not (config.wakatime_token or config.wakatime_api_key):
        return None

    headers = _headers(config)

    lifetime = await fetch(
        f"{BASE}/users/current/all_time_since_today",
        headers=headers,
    )

    if lifetime.status != 200:
        raise RuntimeError(f"wakatime lifetime returned {lifetime.status}")

    lifetime_data = await lifetime.json()

    week = await fetch(
        f"{BASE}/users/current/summaries?range=last_7_days",
        headers=headers,
    )

    if week.status != 200:
        raise RuntimeError(f"wakatime week returned {week.status}")

    week_data = await week.json()

    days = week_data.get("data") or []
    languages = _week_totals(days, "languages")
    projects = _week_totals(days, "projects")

    return {
        "total": (lifetime_data.get("data") or {}).get("text", "0 hrs"),
        "totalSeconds": (lifetime_data.get("data") or {}).get("total_seconds", 0),
        "weekSeconds": sum(
            (day.get("grand_total") or {}).get("total_seconds", 0) for day in days
        ),
        "daily": [
            {
                "date": (day.get("range") or {}).get("date"),
                "seconds": (day.get("grand_total") or {}).get("total_seconds", 0),
            }
            for day in days
        ],
        "languages": languages,
        "projects": projects,
    }
