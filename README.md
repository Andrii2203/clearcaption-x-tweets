# clearcaption-x — scrape X (Twitter) tweets from Python, no X API

Tweets, people (followers, profiles, retweeters), trends, Lists and Communities as plain Python dicts. Runs on Apify ([Tweet Scraper for X](https://apify.com/clearcaption/x-tweet-scraper-complete)), so you need **no X developer account, no cookies, no burner accounts**.

- **Past X's pagination stop:** one search keeps going past the few-hundred / ~2,000 tweet limit (Latest order), no manual date splitting.
- **Dates that work:** `since` / `until` for search, accounts and replies; tweets outside the window are not charged.
- **No duplicates, no placeholder rows:** duplicates are removed before charging, an empty search costs $0.
- **Honest errors:** a failed run raises `ScrapeError` with the reason; tweets collected before the failure are in `err.items`.

## Install
```bash
pip install clearcaption-x
export APIFY_TOKEN=...         # free account: https://console.apify.com/sign-up
```

## Use
```python
from clearcaption_x import run, search, user_tweets, replies

tweets = search("openai lang:en", max_items=500, since="2026-11-01", min_faves=10)
nasa = user_tweets(["nasa", "esa"], per_account=20)
thread = replies("2124807991212032258")
followers = user_tweets("apify", relations=["followers"], max_items=500)   # any actor field works as a keyword
trends = run({"trendCountries": ["US"]})                                   # or pass the whole input
print(tweets[0]["text"], tweets[0]["likeCount"], tweets[0]["author"]["followers"])
```
CLI (JSON lines):
```bash
clearcaption-x search "bitcoin lang:en" -n 200 --since 2026-11-01 > tweets.jsonl
clearcaption-x user nasa spacex -n 100
clearcaption-x replies 2124807991212032258
clearcaption-x run '{"trendCountries": ["US"]}'
```
## What you can collect
<!-- factory:can -->
| You have | Fill in | You get |
|---|---|---|
| Words, hashtags, X operators | `searchTerms` | Tweets, newest first; continues past the point where X stops a search |
| Accounts | `twitterHandles` | The account's own tweets, retweets and replies (`excludeReplies: true` for no replies) |
| A tweet | `startUrls` with its link | The tweet **and** its comments, with nested threads |
| A tweet, comments only | `conversationIds` | Comments; `maxDepth: 1` for direct replies only, `excludeOriginalAuthor` without the author |
| Tweet IDs | `tweetIds` | Exactly these tweets |
| A tweet that people share | `quoteTweetIds`, `retweeterTweetIds` | Quote tweets; the people who retweeted |
| First tweet of a thread | `threadTweetIds` | The thread |
| X List, Community | `listIds`, `communityIds` | Tweets of the List or Community |
| Accounts, and you need people | `relations: ["followers"]` | Followers; also `following`, `verified_followers`, `profile`, `about`, List and Community members |
| A topic, and you need people | `userSearchTerms` | Accounts that match, with bio, followers, links and emails written in the bio |
| A country | `trendCountries` | About 50 current trends |
| Nothing, or words | `mode: "topTweets"`, `topMetric`, `topWindow` | Top tweets of the last day, week or month, every collected tweet in order with its `rank` |
| Words, and you need a fair sample | `searchTerms` + `randomSample: true` | Tweets from random moments between `start` and `end`, not only the newest |
| Two lists of accounts | `followCheckSources`, `followCheckTargets` | One row per pair: does the source follow the target, and the target follow the source back |
| Tweets in many languages | `translateTo: "en"` (any language code) | `translatedText` on every tweet written in another language |

**Any X link works in `startUrls`:** tweet, profile, `/media`, `/followers`, `/following`, search, hashtag, List, Community, trending.
<!-- /factory -->

Any field of the actor input works through `run({...})`, including the field names of `apidojo/tweet-scraper` (`start`, `end`, `sort`, `tweetLanguage`, `minimumFavorites`…).

## Output
No placeholder rows. A tweet has `id`, `url`, `text`, `createdAt`, `lang`, `author{userName, name, followers, …}`, like / retweet / reply / quote / view / bookmark counts, `media` (video `.mp4` links), `entities`, `quoted_tweet`, `retweeted_tweet`, reply fields, `conversationId`.

## Price
<!-- factory:price -->
**$0.20 per 1,000 rows** ($0.0002 per unique row saved: a tweet, a person, a trend). You pay only for unique rows that pass your filters: duplicates, tweets outside your dates, skipped targets and empty searches cost $0. Set *Max cost per run* to cap spending.

**Two extras, from 26 December 2026, are priced on their own, only when you use them:** a follow check (`followCheckSources`) is **$1.20 per 1,000 pairs** ($0.0012 per pair; accounts that do not exist are free), and translation (`translateTo`) adds **$0.15 per 1,000 translated tweets** (tweets already in your language are not translated and not charged).

**Free plan limit:** up to 10 data requests per run. One request returns about 20 tweets, so a search gives about 200; filters, several targets or thin results can use the requests up sooner. The run keeps what it saved and says so in its status. Any paid Apify plan has no such limit.
<!-- /factory -->

## Use from AI agents (MCP)
`https://mcp.apify.com?tools=clearcaption/x-tweet-scraper-complete` with header `Authorization: Bearer <APIFY_TOKEN>` — works in Claude, Cursor, VS Code and other MCP clients. Listed in the official MCP registry as `io.github.Andrii2203/clearcaption-x-tweets`.

## Where the data comes from
The actor reads public X data through a third-party X data API provider. Your queries and handles are sent to it to fetch tweets; results are stored only in your Apify dataset.

## License
MIT for this client. The hosted actor is a paid Apify service.
