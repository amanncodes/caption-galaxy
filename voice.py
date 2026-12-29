"""Voiceprint by year."""
from db import connect


def run():
    con = connect()
    table = con.execute(r"""
        SELECT year(date) AS year, count(*) AS captions,
               round(avg(len(regexp_split_to_array(trim(text), '\s+'))), 1) AS words,
               round(avg((text = lower(text))::INT), 2) AS lowercase,
               round(avg(regexp_matches(text, '\([^)]+\)')::INT), 2) AS asides,
               round(avg(contains(text, '?')::INT), 2) AS questions
        FROM captions GROUP BY year ORDER BY year""").df()
    con.close()
    return "\n" + table.to_string(index=False)