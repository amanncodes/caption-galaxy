"One DuckDB file holds everything."
import duckdb

DB = "galaxy.duckdb"
MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


def connect():
    con = duckdb.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS captions(
        id VARCHAR PRIMARY KEY, caption VARCHAR, text VARCHAR, date DATE, likes INTEGER)""")
    con.execute("CREATE TABLE IF NOT EXISTS vectors(id VARCHAR PRIMARY KEY, vec FLOAT[])")
    return con