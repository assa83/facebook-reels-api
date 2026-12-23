"""Search Facebook Reels by keyword, or get the newest reels of a page, and save them to a CSV.

Usage:
  python example.py "specialty coffee" "#latteart"
  python example.py --page nasa barilla --max 20
  python example.py "pasta recipe" --max 40 --after "30 days"
"""
import argparse
import csv
import os
import sys

from apify_client import ApifyClient

ACTOR = "lagenuina_agency/facebook-reels-scraper"
# CSV columns = output fields of the actor. `error` and `message` are filled only on failed (free) rows.
FIELDS = ["videoUrl", "creatorName", "publishedAt", "viewCount", "reactionCount", "commentCount", "shareCount",
          "durationSeconds", "title", "transcript", "input", "error", "message"]


def write_csv(items, path):
    """One row per video. A value Facebook does not show (null) stays empty. Returns the number of videos."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(items)
    return sum(1 for it in items if not it.get("error"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("keywords", nargs="*", help="keywords or #hashtags to search in Facebook videos and reels")
    p.add_argument("--page", nargs="+", default=[], help="page or profile URLs or names: their newest reels and videos")
    p.add_argument("--max", type=int, default=20, help="max videos per keyword or page")
    p.add_argument("--after", help='only videos posted after this date: 2026-12-01 or "30 days"')
    p.add_argument("--out", default="reels.csv", help="output CSV file")
    a = p.parse_args()
    if not a.keywords and not a.page:
        p.error("pass at least one keyword or --page")
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first: https://console.apify.com/settings/integrations")

    run_input = {"searchQueries": a.keywords, "profileUrls": a.page, "maxReelsPerProfile": a.max}
    if a.after:
        run_input["postedAfter"] = a.after
    client = ApifyClient(token)
    run = client.actor(ACTOR).call(run_input=run_input)
    items = client.dataset(run["defaultDatasetId"]).list_items().items

    ok = write_csv(items, a.out)
    print(f"{ok} video(s), {len(items) - ok} failed (not charged) -> {a.out}")


if __name__ == "__main__":
    main()
