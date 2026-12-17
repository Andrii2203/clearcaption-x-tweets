"""Offline test ($0): fake Apify API -> checks inputs, polling, paging, errors. Run: python test_offline.py"""
import json
import clearcaption_x as cx


class R:
    def __init__(self, data):
        self._d = data

    def json(self):
        return self._d

    def raise_for_status(self):
        pass


calls = []
state = {"status": "SUCCEEDED", "polls": 0, "n": 2500}


def post(url, headers=None, json=None, timeout=None):
    calls.append(("POST", url, json))
    return R({"data": {"id": "RUN1"}})


def get(url, headers=None, params=None, timeout=None):
    calls.append(("GET", url, params))
    if url.endswith("/actor-runs/RUN1"):
        state["polls"] += 1
        st = "RUNNING" if state["polls"] < 2 else state["status"]
        return R({"data": {"status": st, "defaultDatasetId": "DS", "statusMessage": "0 tweets: provider down"}})
    off = params["offset"]
    return R([{"id": str(i)} for i in range(off, min(off + params["limit"], state["n"]))])


cx.requests.post, cx.requests.get, cx.time.sleep = post, get, lambda s: None
ok = 0
rows = cx.search("openai lang:en", max_items=2500, since="2026-11-01", token="T", min_faves=5)
inp = calls[0][2]
ok += inp == {"searchTerms": ["openai lang:en"], "queryType": "Latest", "maxItems": 2500, "since": "2026-11-01", "min_faves": 5}
ok += len(rows) == 2500 and len({r["id"] for r in rows}) == 2500          # 3 dataset pages, no loss
calls.clear(); state.update(polls=0, n=40)
cx.user_tweets(["@nasa", "esa"], max_items=40, per_account=20, token="T")
ok += calls[0][2] == {"twitterHandles": ["nasa", "esa"], "maxItems": 40, "maxItemsPerTarget": 20}
calls.clear(); state.update(polls=0, n=3)
cx.replies(2124807991212032258, token="T")
ok += calls[0][2]["conversationIds"] == ["2124807991212032258"]
calls.clear(); state.update(polls=0, n=7, status="FAILED")
try:
    cx.search("x", token="T"); err = None
except cx.ScrapeError as e:
    err = e
ok += err is not None and len(err.items) == 7 and "provider down" in str(err)   # partial data kept
calls.clear(); state.update(polls=0, n=3, status="SUCCEEDED")
cx.user_tweets("nasa", token="T", relations=["followers"])
ok += calls[0][2] == {"twitterHandles": ["nasa"], "maxItems": 100, "relations": ["followers"]}   # any actor field passes through
calls.clear(); state.update(polls=0, n=3)
cx.replies("1", token="T", maxDepth=1)
ok += calls[0][2]["maxDepth"] == 1
print(f"PASSED {ok} of 7")
