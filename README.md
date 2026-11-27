# clearcaption-x — scrape X (Twitter) tweets from Python, no X API

Search, account timelines and reply threads as plain Python dicts. Runs on Apify ([Tweet Scraper for X](https://apify.com/clearcaption/x-tweet-scraper-complete)), so you need **no X developer account, no cookies, no burner accounts**.

- **Past X's pagination stop:** one search keeps going past the few-hundred / ~2,000 tweet limit (Latest order), no manual date splitting.
- **Dates that work:** `since` / `until` for search, accounts and replies; tweets outside the window are not charged.
- **No duplicates, no placeholder rows:** duplicates are removed before charging, an empty search costs $0.
- **Honest errors:** a failed run raises `ScrapeError` with the reason; tweets collected before the failure are in `err.items`.

## Install
```bash
pip install requests          # the only dependency; copy clearcaption_x.py into your project
export APIFY_TOKEN=...         # free account: https://console.apify.com/sign-up
```

## Use
```python
from clearcaption_x import search, user_tweets, replies

tweets = search("openai lang:en", max_items=500, since="2026-11-01", min_faves=10)
nasa = user_tweets(["nasa", "esa"], per_account=20)
thread = replies("2124807991212032258")
print(tweets[0]["text"], tweets[0]["likeCount"], tweets[0]["author"]["followers"])
```
CLI (JSON lines):
```bash
python clearcaption_x.py search "bitcoin lang:en" -n 200 --since 2026-11-01 > tweets.jsonl
python clearcaption_x.py user nasa spacex -n 100
python clearcaption_x.py replies 2124807991212032258
```
Any field of the actor input works through `run({...})`, including the field names of `apidojo/tweet-scraper` (`start`, `end`, `sort`, `tweetLanguage`, `minimumFavorites`…).

## Output
Every row is a real tweet: `id`, `url`, `text`, `createdAt`, `lang`, `author{userName, name, followers, …}`, like / retweet / reply / quote / view / bookmark counts, `media` (video `.mp4` links), `entities`, `quoted_tweet`, `retweeted_tweet`, reply fields, `conversationId`.

## Price
$0.20 per 1,000 unique tweets, billed by Apify per tweet; no subscription. Duplicates, out-of-window tweets and empty searches cost $0.

## Use from AI agents (MCP)
`https://mcp.apify.com?tools=clearcaption/x-tweet-scraper-complete` with header `Authorization: Bearer <APIFY_TOKEN>` — works in Claude, Cursor, VS Code and other MCP clients. Listed in the official MCP registry as `io.github.Andrii2203/clearcaption-x-tweets`.

## Where the data comes from
The actor reads public X data through a third-party X data API provider. Your queries and handles are sent to it to fetch tweets; results are stored only in your Apify dataset.

## License
MIT for this client. The hosted actor is a paid Apify service.
