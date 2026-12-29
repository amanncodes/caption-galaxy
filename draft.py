"""Place an unpublished caption on the map, next to its closest published ones."""
import numpy as np

from db import connect
from embed import model
from load import clean
from themes import export, load_vectors


def place(draft):
    con = connect()
    df, vectors = load_vectors(con)
    vec = model().encode([clean(draft)], normalize_embeddings=True)[0]
    scores = vectors @ vec
    top = np.argsort(-scores)[:3]
    points = con.execute("SELECT * FROM points").df().set_index("id")
    near = points.loc[df["id"].iloc[top]]
    theme = near["theme"].mode()[0]
    print(f"\nClosest theme: {theme}")
    for i, caption in zip(top, near["caption"]):
        print(f"  {scores[i]:.2f}  {caption}")
    # Added to the exported file only, so drafts never mix into your captions.
    points = points.reset_index()
    points.loc[len(points)] = ["draft", len(points), near["x"].mean(), near["y"].mean(), "your draft", draft]
    export(points[["id", "index", "x", "y", "theme", "caption"]].sort_values("index"))
    con.close()