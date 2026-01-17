# Reddit Monitor Bot (Personal/Educational)

This is a small personal learning project that monitors a limited set of subreddits for new posts and stores basic metadata in a local SQLite database. The goal is to practice building an alerting/analytics pipeline (ingest → store → aggregate → notify) while respecting Reddit API rules and rate limits.

## What it does
- Polls a small list of subreddits for **new submissions**
- Stores minimal fields (IDs, timestamps, subreddit, title/body text, url, author)
- De-duplicates by Reddit ID so the same post is not inserted twice
- Runs at a low frequency (default: 60 seconds between polls)

## Data handling
- Minimal data stored for analysis (no attempts to deanonymize users)
- Intended for personal/educational use only
- You can delete the database at any time (`data/reddit.db`)

## Rate limiting / scope
- Monitors only subreddits you specify in `SUBREDDITS`
- Requests are limited by polling with a configurable sleep interval
- Default polling is once per minute

## Setup
1. Create a Reddit app (type: **script**) and copy your credentials.
2. Create a `.env` file based on `.env.example`
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
4. Run:
   python -m src.monitor