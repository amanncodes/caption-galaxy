"""Embed only the captions that have no vector yet."""
from functools import lru_cache

from db import MODEL, connect


@lru_cache
def model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL)


def run():
    con = connect()
    new = con.execute("SELECT id, text FROM captions WHERE id NOT IN (SELECT id FROM vectors)").fetchall()
    if new:
        vecs = model().encode([text for _, text in new], normalize_embeddings=True)
        con.executemany("INSERT INTO vectors VALUES (?, ?)", [(i, v.tolist()) for (i, _), v in zip(new, vecs)])
    con.close()
    return f"{len(new)} new, rest cached"