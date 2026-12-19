#!/usr/bin/env node
/**
 * reel-analysis.js — scrape an Instagram Reel, download it, and analyse it with Gemini.
 *
 * Template for Mode A of the short-form-video-script skill. This is the same procedure the
 * skill describes in Steps 3-4, materialised so it is not regenerated from prose every run.
 *
 * UNVERIFIED — this template cannot be executed in consolidation: it needs live credentials
 * and network access to Apify and Google AI. Treat it as a starting point, run it, and fix
 * whatever the current API surfaces complain about. Apify actors are renamed and deprecated
 * frequently; if all three variants below return nothing, switch to Mode B rather than
 * guessing actor names.
 *
 * Prerequisites:
 *   Node.js 18+
 *   npm install apify-client @google/generative-ai
 *   export APIFY_API_TOKEN=your_token
 *   export GOOGLE_AI_API_KEY=your_key
 *
 * Usage:
 *   node reel-analysis.js <reel-url> [audience-description]
 *
 * Output (under ~/Desktop/Reels/):
 *   downloads/{username}_{shortCode}.mp4
 *   reel_data_{shortCode}.json
 *   analysis_reference_{shortCode}.md
 */

const fs = require('fs');
const path = require('path');
const { ApifyClient } = require('apify-client');
const { GoogleGenerativeAI } = require('@google/generative-ai');

const reelUrl = process.argv[2];
const audience = process.argv[3] || 'my audience';

if (!reelUrl) {
  console.error('Usage: node reel-analysis.js <reel-url> [audience-description]');
  process.exit(1);
}

const token = process.env.APIFY_API_TOKEN;
const apiKey = process.env.GOOGLE_AI_API_KEY;
if (!token || !apiKey) {
  console.error('Missing APIFY_API_TOKEN and/or GOOGLE_AI_API_KEY. Set both before running.');
  process.exit(1);
}

const OUT_DIR = path.join(require('os').homedir(), 'Desktop', 'Reels');
const DOWNLOAD_DIR = path.join(OUT_DIR, 'downloads');
fs.mkdirSync(DOWNLOAD_DIR, { recursive: true });

const shortCode = (() => {
  const m = reelUrl.match(/\/(?:reel|reels|p)\/([^/?#]+)/);
  return m ? m[1] : 'reference';
})();

const apify = new ApifyClient({ token });

/**
 * Step 3 — scrape the reel. Three actor variants, tried in order; the first that returns an
 * item wins. Never fabricate a result if all three return nothing.
 */
async function scrapeReel() {
  const variants = [
    { actor: 'apify/instagram-reel-scraper', input: { directUrls: [reelUrl], resultsLimit: 1 } },
    { actor: 'apify/instagram-reel-scraper', input: { urls: [reelUrl], resultsLimit: 1 } },
    { actor: 'apify/instagram-scraper', input: { directUrls: [reelUrl], resultsType: 'posts', resultsLimit: 1 } },
  ];

  for (const v of variants) {
    try {
      const run = await apify.actor(v.actor).call(v.input);
      const { items } = await apify.dataset(run.defaultDatasetId).listItems();
      if (items && items.length > 0) {
        console.log(`Scrape succeeded via ${v.actor}`);
        return items[0];
      }
    } catch (err) {
      console.error(`${v.actor} failed: ${err.message}`);
    }
  }
  return null;
}

async function downloadVideo(item) {
  const videoUrl = item.videoUrl || (item.videos && item.videos[0] && item.videos[0].url);
  if (!videoUrl) throw new Error('No videoUrl in scraped item');

  const username = item.authorMeta && item.authorMeta.username
    ? item.authorMeta.username
    : 'unknown';
  const dest = path.join(DOWNLOAD_DIR, `${username}_${shortCode}.mp4`);

  const res = await fetch(videoUrl);
  if (!res.ok) throw new Error(`Download failed: HTTP ${res.status}`);
  const buf = Buffer.from(await res.arrayBuffer());
  fs.writeFileSync(dest, buf);
  console.log(`Downloaded ${dest} (${buf.length} bytes)`);
  return dest;
}

/**
 * Step 4 — analyse the downloaded video with Gemini. The prompt is exact; do not paraphrase it.
 */
async function analyseVideo(videoPath) {
  const genAI = new GoogleGenerativeAI(apiKey);
  const model = genAI.getGenerativeModel({ model: 'gemini-2.5-flash' });

  const bytes = fs.readFileSync(videoPath);
  const base64 = bytes.toString('base64');

  const prompt = `I'm studying this Reel to write my own script in a similar style for my audience of ${audience}.

## Full Transcript
- Transcribe EVERY word with timestamps

## Hook
- Exact first words spoken
- Word count of the hook
- What makes it stop the scroll?

## Language Patterns
- Average sentence length
- You/your vs I/me ratio
- Transitions between points
- Where are the 'just' minimisers?

## Structure
- Total duration
- Section breakdown with timings
- What's the before/after moment?
- What's the CTA?

## One key insight
- The single most important technique to learn from this Reel`;

  const result = await model.generateContent([
    { text: prompt },
    { inlineData: { mimeType: 'video/mp4', data: base64 } },
  ]);
  return result.response.text();
}

(async () => {
  const item = await scrapeReel();
  if (!item) {
    console.error('All three Apify variants returned nothing. Report this and switch to Mode B.');
    console.error('Do NOT fabricate analysis.');
    process.exit(2);
  }

  fs.writeFileSync(
    path.join(OUT_DIR, `reel_data_${shortCode}.json`),
    JSON.stringify(item, null, 2),
  );

  const videoPath = await downloadVideo(item);

  // Confirm real metadata before continuing. Never invent views, likes, or captions.
  const views = item.videoViewCount || item.playCount || 'unknown';
  const likes = item.likesCount || 'unknown';
  const comments = item.commentCount || 'unknown';
  const caption = (item.caption || '').slice(0, 200);
  console.log(`Views: ${views} | Likes: ${likes} | Comments: ${comments}`);
  console.log(`Caption (first 200 chars): ${caption}`);

  const analysis = await analyseVideo(videoPath);
  fs.writeFileSync(path.join(OUT_DIR, `analysis_reference_${shortCode}.md`), analysis);
  console.log(`Analysis written to analysis_reference_${shortCode}.md`);
})().catch((err) => {
  console.error(`Failed: ${err.message}`);
  process.exit(1);
});
