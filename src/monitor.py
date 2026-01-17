import os
import time
from typing import List

import praw
from dotenv import load_dotenv

from .storage import connect, init_db, upsert_submission


def get_env(name: str, default: str = "") -> str:
    val = os.getenv(name)
    return val.strip() if val else default


def parse_subreddits(csv: str) -> List[str]:
    parts = [p.strip() for p in csv.split(",") if p.strip()]
    # Basic safety: prevent empty / overly broad monitoring
    return parts[:20]  # cap list size for personal project use


def build_reddit_client() -> praw.Reddit:
    client_id = get_env("REDDIT_CLIENT_ID")
    client_secret = get_env("REDDIT_CLIENT_SECRET")
    username = get_env("REDDIT_USERNAME")
    password = get_env("REDDIT_PASSWORD")
    user_agent = get_env("REDDIT_USER_AGENT", "script:reddit-monitor-bot:v0.1 (by u/unknown)")

    if not all([client_id, client_secret, username, password]):
        raise RuntimeError(
            "Missing Reddit credentials. Fill in your .env using .env.example."
        )

    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        username=username,
        password=password,
        user_agent=user_agent,
    )


def main() -> None:
    load_dotenv()

    subreddits = parse_subreddits(get_env("SUBREDDITS", "MachineLearning"))
    poll_seconds = int(get_env("POLL_SECONDS", "60"))

    reddit = build_reddit_client()

    conn = connect()
    init_db(conn)

    print(f"[monitor] subreddits={subreddits} poll_seconds={poll_seconds}")

    while True:
        try:
            for sub in subreddits:
                sr = reddit.subreddit(sub)

                # Poll only a small number of newest posts per loop
                for submission in sr.new(limit=25):
                    row = {
                        "id": submission.id,
                        "subreddit": str(submission.subreddit),
                        "created_utc": int(submission.created_utc),
                        "title": submission.title,
                        "selftext": submission.selftext,
                        "url": submission.url,
                        "author": str(submission.author) if submission.author else None,
                    }
                    inserted = upsert_submission(conn, row)
                    if inserted:
                        print(f"[new] r/{row['subreddit']} | {row['id']} | {row['title'][:80]}")

            time.sleep(max(10, poll_seconds))  # keep polling reasonable

        except KeyboardInterrupt:
            print("\n[monitor] stopping...")
            break
        except Exception as e:
            # Basic resiliency: log and back off
            print(f"[error] {e}")
            time.sleep(30)


if __name__ == "__main__":
    main()
