# fetch.py
from getpass import getpass
import pandas as pd
from instagrapi import Client

cl = Client()
cl.delay_range = [2, 5]
cl.login(input("username: "), getpass("password: "))

user_id = cl.user_id_from_username(input("page to read: "))
posts = cl.user_medias(user_id, amount=100)
pd.DataFrame([{"caption": p.caption_text, "date": p.taken_at.date()} for p in posts]
            ).to_csv("captions.csv", index=False)