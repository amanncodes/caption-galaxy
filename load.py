"""captions.csv -> captions table. Makes the table match the CSV."""
import hashlib
import re

import pandas as pd

from db import connect


def clean(caption):
    return re.sub(r"(https?://\S+|[#@]\S+)", " ", caption).strip()


def run():
    df = pd.read_csv("captions.csv")
    df["caption"] = df["caption"].fillna("").astype(str)
    df["text"] = df["caption"].map(clean)
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date if "date" in df else None
    df["likes"] = pd.to_numeric(df["likes"], errors="coerce").astype("Int64") if "likes" in df else pd.NA
    df["id"] = [hashlib.sha1(f"{c}|{d}".encode()).hexdigest()[:16] for c, d in zip(df["caption"], df["date"])]
    df = df[df["text"] != ""].drop_duplicates("id")
    rows = df[["id", "caption", "text", "date", "likes"]]
    con = connect()
    con.execute("DELETE FROM captions")
    con.execute("INSERT INTO captions SELECT * FROM rows")
    con.close()
    return f"{len(rows)} captions"