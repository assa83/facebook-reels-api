// Facebook Reels by keyword, or the newest reels of a page: one line per video.
// Usage: node example.mjs "specialty coffee"
//        node example.mjs --page nasa barilla
import { ApifyClient } from 'apify-client';

const token = process.env.APIFY_TOKEN;
if (!token) {
    console.error('Set APIFY_TOKEN first: https://console.apify.com/settings/integrations');
    process.exit(1);
}

const args = process.argv.slice(2);
const input = args[0] === '--page'
    ? { profileUrls: args.slice(1) }
    : { searchQueries: args.length ? args : ['specialty coffee'] };
const client = new ApifyClient({ token });
const run = await client.actor('lagenuina_agency/facebook-reels-scraper').call({ ...input, maxReelsPerProfile: 10 });
const { items } = await client.dataset(run.defaultDatasetId).listItems();
for (const it of items) {
    if (it.error) console.log(`# ${it.input}: ${it.error} - ${it.message}`);
    else console.log(`${it.viewCount ?? '?'} views | ${it.publishedAt?.slice(0, 10)} | ${it.creatorName} | ${it.videoUrl}${it.hasTranscript ? ' | transcript' : ''}\n  ${it.title}`);
}
