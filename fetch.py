"""A page's captions -> captions.csv. Reuses one saved session and only reads."""
from getpass import getpass
from pathlib import Path

import pandas as pd
from instagrapi import Client
from instagrapi.exceptions import ChallengeRequired, LoginRequired, PleaseWaitFewMinutes

SESSION = Path("session.json")
MAX_POSTS = 100


def login():
    cl = Client()
    cl.delay_range = [2, 5]  # seconds between requests
    saved = SESSION.exists()
    if saved:
        cl.load_settings(SESSION)  # same device and cookies as last time
        try:
            cl.account_info()
            return cl
        except LoginRequired:
            print("Saved session expired, logging in again.")
    cl.login(input("Your (spare) username: "), getpass("Password: "), relogin=saved)
    cl.dump_settings(SESSION)
    return cl


def main():
    try:
        cl = login()
        user_id = cl.user_id_from_username(input("Page to read: ").strip())
        posts = cl.user_medias(user_id, amount=MAX_POSTS)
    except (ChallengeRequired, PleaseWaitFewMinutes) as e:
        raise SystemExit(f"Instagram pushed back ({type(e).__name__}). Stop here and try another day.")
    if not posts:
        raise SystemExit("No posts returned; captions.csv left as it was.")
    pd.DataFrame([{"caption": p.caption_text, "date": p.taken_at.date(), "likes": p.like_count} for p in posts]
                 ).to_csv("captions.csv", index=False)
    print(f"Saved {len(posts)} posts to captions.csv")


if __name__ == "__main__":
    main()    feat: add Caption Galaxy browser visualization