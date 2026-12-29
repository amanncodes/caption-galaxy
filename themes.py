"""Positions, number of themes, theme names -> points table -> points.arrow."""
import numpy as np
import pandas as pd
import pyarrow as pa
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.metrics import silhouette_score

from db import connect
from embed import model

STOP = list(set(ENGLISH_STOP_WORDS) | set(
    "hai hain tha thi the ka ki ke ko se me mein main aur par bhi nahi na toh to ye yeh wo woh kya jo ek "
    "mera meri mere tum tera teri hum apna just like dont".split()))


def load_vectors(con):
    df = con.execute("SELECT c.*, v.vec FROM captions c JOIN vectors v USING (id) ORDER BY date, id").df()
    return df, np.array(df.pop("vec").tolist(), dtype=np.float32)


def best_clusters(vectors):
    best = None
    for k in range(2, min(9, len(vectors) // 10 + 2)):
        labels = KMeans(k, n_init=10, random_state=42).fit_predict(vectors)
        score = silhouette_score(vectors, labels, metric="cosine")
        if best is None or score > best[0]:
            best = (score, labels)
    return best[1]


def name_themes(texts, labels):
    from keybert import KeyBERT
    kw = KeyBERT(model=model())
    names = {}
    for k in sorted(set(labels)):
        joined = ". ".join(texts[labels == k])
        words = kw.extract_keywords(joined, stop_words=STOP, top_n=3, use_mmr=True, diversity=0.5)
        names[k] = f"{k + 1}. " + (", ".join(w for w, _ in words) or "untitled")
    return names


def export(points):
    """Arrow is read by the browser's DuckDB without downloading anything extra."""
    table = pa.Table.from_pandas(points, preserve_index=False)
    with pa.OSFile("points.arrow", "wb") as sink, pa.ipc.new_stream(sink, table.schema) as writer:
        writer.write_table(table)


def run():
    import umap
    con = connect()
    df, vectors = load_vectors(con)
    if len(df) < 10:
        raise SystemExit("Need at least 10 captions.")
    xy = umap.UMAP(n_neighbors=min(15, len(df) - 1), metric="cosine", random_state=42).fit_transform(vectors)
    labels = best_clusters(vectors)
    names = name_themes(df["text"].to_numpy(), labels)
    points = pd.DataFrame({
        "id": df["id"], "index": np.arange(len(df)), "x": xy[:, 0], "y": xy[:, 1],
        "theme": [names[k] for k in labels], "caption": df["caption"]})
    con.execute("CREATE OR REPLACE TABLE points AS SELECT * FROM points")
    export(points)
    con.close()
    return f"{len(names)} themes: " + " | ".join(names.values())