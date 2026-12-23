# Facebook Reels API in Python and JavaScript – working example

A **Facebook Reels API** without login: **search Facebook videos and reels by keyword**, get the **newest reels of any page or profile**, or pass single reel URLs. Each video comes with views, reactions, comments, caption, creator, date, the **HD and SD MP4 links** and the **transcript** when Facebook has captions, from Python, JavaScript, n8n or any AI agent (MCP). Schedule it as a **monitor** to get only the new reels of the pages you follow.

Powered by the [Facebook Reels Scraper & Video Search](https://apify.com/lagenuina_agency/facebook-reels-scraper) actor on Apify. No Facebook account, no cookies, no login.

## Example output (real result, shortened)

```json
{
  "videoId": "1668289891163138",
  "videoUrl": "https://www.facebook.com/reel/1668289891163138/",
  "videoType": "reel",
  "title": "Let's make Million Dollar Rigatoni!",
  "publishedAt": "2026-05-25T12:05:10.000Z",
  "viewCount": 779351,
  "viewCountIsRounded": false,
  "reactionCount": 28734,
  "commentCount": 393,
  "shareCount": 3416,
  "durationSeconds": 166.7,
  "videoMp4HdUrl": "https://video-hou1-1.xx.fbcdn.net/o1/v/t2/f2/m366/...",
  "videoMp4SdUrl": "https://video-hou1-1.xx.fbcdn.net/o1/v/t2/f2/m412/...",
  "mp4ExpiresAt": "2026-12-26T17:24:32.000Z",
  "width": 1080,
  "height": 1920,
  "creatorName": "Easy Cooking Hub",
  "creatorUrl": "https://www.facebook.com/people/Easy-Cooking-Hub/61572155081404/",
  "captionsLanguage": "en_US",
  "hasTranscript": true,
  "transcript": "Let's make Million Dollar Rigatoni. I made this before with spaghetti and it was my second most viral video. ...",
  "transcriptCues": [{ "start": 0, "end": 3.565, "text": "Let's make Million Dollar Rigatoni. I made this before" }],
  "query": "pasta recipe"
}
```

## Quickstart (3 steps)

1. Create a free Apify account and copy your API token from [Settings → Integrations](https://console.apify.com/settings/integrations).
2. Put it in an environment variable (never in code): `export APIFY_TOKEN=your_token`
3. Run the example:

```bash
pip install -r python/requirements.txt
python python/example.py "specialty coffee"
python python/example.py --page nasa barilla --max 20 --after "30 days"
```

It writes `reels.csv`, one row per video: URL, creator, date, views, reactions, comments, shares, duration, title and transcript (when there is one).

JavaScript: `cd js && npm install && node example.mjs "specialty coffee"` (or `node example.mjs --page nasa`)

## Examples

**Python** (`pip install "apify-client<2"`)

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("lagenuina_agency/facebook-reels-scraper").call(run_input={
    "searchQueries": ["specialty coffee"],
    "maxReelsPerProfile": 10,
})
for v in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(v.get("viewCount"), v.get("videoUrl"), v.get("title") or v.get("message"))
```

**JavaScript / Node.js** (`npm install apify-client`)

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('lagenuina_agency/facebook-reels-scraper').call({ profileUrls: ['nasa'], maxReelsPerProfile: 10 });
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.map((it) => [it.viewCount, it.videoUrl, it.title]));
```

**cURL / any language** – one HTTP call, results in the response:

```bash
curl -X POST "https://api.apify.com/v2/acts/lagenuina_agency~facebook-reels-scraper/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"searchQueries": ["specialty coffee"], "maxReelsPerProfile": 10}'
```

Main inputs: `searchQueries` (keywords or #hashtags), `profileUrls` (page or profile URLs, or plain names), `startUrls` (single `/reel/...`, `/watch/?v=...`, `/share/r/...`, `fb.watch/...` links), `maxReelsPerProfile` (per keyword or page, default 20), `maxResults`, `postedAfter` / `postedBefore` (a date or `"7 days"`), `keywordFilter`, `onlyNew` + `monitorStoreName` (monitor), `includeTranscript`. You can mix keywords, pages and URLs in one run. All fields are documented on the [actor page](https://apify.com/lagenuina_agency/facebook-reels-scraper) (Input tab).

Good to know:

- A value Facebook does not show is `null`, never 0. The share count is hidden on some videos, and `viewCountIsRounded` tells you when Facebook shows only "15K" instead of the exact number.
- `transcript` and `transcriptCues` are filled only when Facebook has captions for the video (`hasTranscript`).
- MP4 links expire after a few days (`mp4ExpiresAt`): download the files you need.
- Only public videos that Facebook shows without login. Search results follow Facebook's relevance and are many, never "all".
- What cannot be scraped comes back as a free row with `error` (`not_found`, `no_videos`, `no_results`, `partial`, `blocked`, `invalid_input`) and `message`.

## n8n workflow (daily page monitor)

[`n8n/workflow.json`](n8n/workflow.json): every day 08:00 → only the **new** reels and videos of the NASA and Barilla pages since the last run (`onlyNew`) → one row per video (page, date, URL, views, reactions, comments, shares, title, transcript) → append to Google Sheets.

1. In n8n: **Workflows → Import from File** and pick `n8n/workflow.json`.
2. Create a **Header Auth** credential named `Apify API token` with name `Authorization` and value `Bearer <your token>`, and select it in the *Run Apify actor* node.
3. Edit the JSON body (your pages), set your Google Sheet ID and activate.

The first run returns the newest videos of each page (up to `maxReelsPerProfile`), the next ones only what is new, so you pay only for new videos. The `run-sync-get-dataset-items` endpoint waits up to 300 s; for bigger runs use `/runs` plus a webhook.

## Use with AI agents (MCP)

Give Claude, ChatGPT, Cursor or any MCP client this actor as a tool, then ask *"find this month's most viewed Facebook reels about sourdough and summarise the hooks"* or *"what did the NASA page post this week?"*:

```json
{
  "mcpServers": {
    "facebook-reels-scraper": {
      "url": "https://mcp.apify.com/?actors=lagenuina_agency/facebook-reels-scraper"
    }
  }
}
```

Sign in with Apify OAuth when asked, or send `Authorization: Bearer <APIFY_TOKEN>`.

## Pricing

Pay per video (metadata, MP4 links and transcript), platform usage and proxies included, no start fee:

| Apify plan | Per 1,000 videos |
|---|---|
| Free | $3.60 |
| Bronze | $2.80 |
| Silver | $2.40 |
| Gold, Platinum, Diamond | $2.00 |

Failed, filtered and duplicate videos are free. See [lagenuina_agency/facebook-reels-scraper](https://apify.com/lagenuina_agency/facebook-reels-scraper).

## More tools from Quelli di Carne Genuina

- **Ad intelligence:** [Google Ads Transparency](https://github.com/assa83/google-ads-transparency-api) · [Meta Ad Library](https://github.com/assa83/facebook-ad-library-api) · [TikTok Top Ads](https://github.com/assa83/tiktok-top-ads-api) · [LinkedIn Ad Library](https://github.com/assa83/linkedin-ad-library-api)
- **Competitor & SEO research:** [Similarweb traffic](https://github.com/assa83/similarweb-traffic-api) · [Google Trends](https://github.com/assa83/google-trends-api-python) · [Google Play](https://github.com/assa83/google-play-scraper-api)
- **Travel prices:** [Google Hotels](https://github.com/assa83/google-hotels-prices-api) · [Google Flights](https://github.com/assa83/google-flights-api) · [Airbnb](https://github.com/assa83/airbnb-prices-api)
- **Retail prices:** [Woolworths & Coles](https://github.com/assa83/australian-supermarket-prices-api)
- **Content & social data:** [TikTok transcripts](https://github.com/assa83/tiktok-transcript-api) · [YouTube transcripts](https://github.com/assa83/youtube-transcript-scraper-api) · [YouTube comments](https://github.com/assa83/youtube-comments-api) · [Threads](https://github.com/assa83/threads-scraper-api) · [Medium](https://github.com/assa83/medium-scraper-api) · [Likee](https://github.com/assa83/likee-scraper-api)

All actors: [apify.com/lagenuina_agency](https://apify.com/lagenuina_agency) · Tutorials: [assa83.github.io](https://assa83.github.io)

## Disclaimer

Independent, not affiliated with or endorsed by Meta or Facebook. It reads only what Facebook shows to visitors who are not logged in. The videos belong to their authors: respect their copyright, and use the data in line with the applicable terms and laws.

## License

[MIT](LICENSE) © Quelli di Carne Genuina
