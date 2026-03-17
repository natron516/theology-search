#!/usr/bin/env python3
"""
Kindle Library Indexer
Reads from local Kindle app database and exports a clean JSON index.
"""

import sqlite3
import json
import os

DB_PATH = os.path.expanduser(
    "~/Library/Containers/com.amazon.Lassen/Data/Library/Protected/BookData.sqlite"
)
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "kindle_library.json")


def build_index():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            ZDISPLAYTITLE as title,
            ZRAWPUBLISHER as publisher,
            ZBOOKID as asin,
            ZRAWREADSTATE as read_state,
            ZRAWPUBLICATIONDATE as pub_date,
            ZSHELF as shelf
        FROM ZBOOK
        WHERE ZDISPLAYTITLE IS NOT NULL
          AND (ZRAWISDICTIONARY IS NULL OR ZRAWISDICTIONARY = 0)
        ORDER BY ZDISPLAYTITLE
    """)

    books = []
    for row in cur.fetchall():
        asin_raw = row["asin"] or ""
        # Extract clean ASIN (format: A:B0XXXXXXXX-0)
        asin = ""
        if ":" in asin_raw:
            asin = asin_raw.split(":")[1].split("-")[0]

        books.append({
            "title": row["title"],
            "publisher": row["publisher"] or "",
            "asin": asin,
            "read": row["read_state"] == 2,
            "url": f"https://www.amazon.com/dp/{asin}" if asin else "",
        })

    conn.close()

    with open(OUTPUT_PATH, "w") as f:
        json.dump(books, f, indent=2)

    print(f"✅ Indexed {len(books)} books → kindle_library.json")
    return books


if __name__ == "__main__":
    build_index()
