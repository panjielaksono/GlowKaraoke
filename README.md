# GlowKaraoke

Glow is a local karaoke web app. Paste a YouTube video or playlist link to play it and look up synced lyrics through LRCLIB. **Float lyrics** opens a lyrics-only window in desktop Chrome.

## Run locally

1. Install Python 3.
2. On Windows, double-click `Start.cmd`. On macOS or Linux, run `python3 Glow.py`.
3. Open [Glow on localhost](http://localhost:3000/) in desktop Chrome. Keep the server running while you use the app.

Use **Preview lyrics** for a silent demo. YouTube handles playback, and LRCLIB receives song searches. Timing adjustments stay in your browser.

## Mixes and compilations

For videos longer than eight minutes, Glow looks for YouTube chapters labeled **Artist – Song** and loads timed lyrics as each chapter starts. If a chapter can't be matched, open **Match a song manually**, enter the artist and song, and enter its start position in the video. **Use current time** fills that field from the player. Select **Use automatic lyrics** to resume chapter matching.

If the timing drifts by the same amount per chapter, open **Mix timing** and enter the change in seconds. For example, `-5` makes the first chapter use 0 seconds, the second use −5, and the third use −10. **Earlier** and **Later** override the mix setting for the current chapter. **Use mix timing for this chapter** clears that override.

Vercel runs the chapter endpoint from `api/chapters.py`. It reads public YouTube chapter metadata. You can also set `YOUTUBE_API_KEY` as a server-side environment variable to read timestamped descriptions using the YouTube Data API.
