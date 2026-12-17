"""clearcaption-x: scrape X (Twitter) tweets from Python without the X API.

Tweets, people (followers, profiles, retweeters), trends, Lists and Communities, run on Apify (Tweet Scraper for X by ClearCaption):
no X developer account, no cookies, no rate-limit juggling. Continues past X's search pagination
stop, since/until dates work, duplicates are removed before charging, an empty search costs $0.

    pip install clearcaption-x            # or just: pip install requests  + copy this file
    export APIFY_TOKEN=...                # free account: https://console.apify.com/sign-up
    from clearcaption_x import search, user_tweets, replies
    search("openai lang:en", max_items=200, since="2026-11-01")
    user_tweets("nasa", max_items=50)
    replies("2124807991212032258")
    user_tweets("nasa", relations=["followers"])          # any actor field works as a keyword
    run({"trendCountries": ["US"]})                       # or pass the whole input

Pricing: $0.20 per 1,000 unique rows, billed by Apify per row; no subscription.
"""
import json
import os
import sys
import time

import requests

ACTOR = os.environ.get("CLEARCAPTION_X_ACTOR", "clearcaption~x-tweet-scraper-complete")
API = "https://api.apify.com/v2"


class ScrapeError(Exception):
    """The run failed (bad input, data source down); the message says why. Partial tweets are kept in .items."""

    def __init__(self, msg, items=None):
        super().__init__(msg)
        self.items = items or []


def run(actor_input, token=None, poll=5, timeout=3600):
    """Low level: any input of the actor (README) -> list of tweet dicts."""
    token = token or os.environ["APIFY_TOKEN"]
    h = {"Authorization": f"Bearer {token}"}
    r = requests.post(f"{API}/acts/{ACTOR}/runs", headers=h, json=actor_input, timeout=60)
    r.raise_for_status()
    rid, t0 = r.json()["data"]["id"], time.time()
    while True:
        st = requests.get(f"{API}/actor-runs/{rid}", headers=h, timeout=60).json()["data"]
        if st["status"] not in ("READY", "RUNNING"):
            break
        if time.time() - t0 > timeout:
            raise ScrapeError(f"run {rid} still running after {timeout}s")
        time.sleep(poll)
    items, off = [], 0
    while True:
        page = requests.get(f"{API}/datasets/{st['defaultDatasetId']}/items", headers=h,
                            params={"offset": off, "limit": 1000, "clean": "true"}, timeout=120).json()
        items += page
        if len(page) < 1000:
            break
        off += 1000
    if st["status"] != "SUCCEEDED":
        raise ScrapeError(f"{st['status']}: {st.get('statusMessage') or ''}".strip(), items)
    return items


def _input(max_items, since, until, extra):
    d = {"maxItems": max_items}
    if since:
        d["since"] = since
    if until:
        d["until"] = until
    d.update({k: v for k, v in extra.items() if v is not None})
    return d


def search(query, max_items=100, since=None, until=None, latest=True, token=None, **filters):
    """X search (advanced operators allowed). filters: any actor field: lang, min_faves, randomSample, translateTo, ..."""
    queries = [query] if isinstance(query, str) else list(query)
    return run({"searchTerms": queries, "queryType": "Latest" if latest else "Top",
                **_input(max_items, since, until, filters)}, token)


def user_tweets(handles, max_items=100, since=None, until=None, per_account=None, token=None, **filters):
    """Account timeline(s). per_account: number from each account. filters: any actor field, e.g. relations=["followers"]."""
    hs = [handles] if isinstance(handles, str) else list(handles)
    return run({"twitterHandles": [h.lstrip("@") for h in hs],
                **_input(max_items, since, until, {"maxItemsPerTarget": per_account, **filters})}, token)


def replies(tweet_ids, max_items=100, since=None, until=None, token=None, **filters):
    """Direct replies and nested reply threads of tweet(s), without duplicates. filters: any actor field, e.g. maxDepth=1."""
    ids = [tweet_ids] if isinstance(tweet_ids, (str, int)) else list(tweet_ids)
    return run({"conversationIds": [str(i) for i in ids], **_input(max_items, since, until, filters)}, token)


def main(argv=None):
    """CLI: clearcaption-x search "openai lang:en" -n 200 | user nasa | replies 2124807991212032258 | run '{"trendCountries": ["US"]}' (JSON lines)"""
    import argparse
    p = argparse.ArgumentParser(prog="clearcaption-x", description=__doc__.split("\n")[0])
    p.add_argument("mode", choices=["search", "user", "replies", "run"])
    p.add_argument("target", nargs="+")
    p.add_argument("-n", "--max-items", type=int, default=100)
    p.add_argument("--since")
    p.add_argument("--until")
    a = p.parse_args(argv)
    fn = {"search": search, "user": user_tweets, "replies": replies}.get(a.mode)
    tgt = a.target[0] if a.mode == "search" and len(a.target) == 1 else a.target
    try:
        rows = run(json.loads(a.target[0])) if a.mode == "run" else fn(tgt, max_items=a.max_items, since=a.since, until=a.until)
    except ScrapeError as e:
        rows = e.items
        print(f"error: {e}", file=sys.stderr)
    for t in rows:
        print(json.dumps(t, ensure_ascii=False))
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
