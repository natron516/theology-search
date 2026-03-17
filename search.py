#!/usr/bin/env python3
"""
Theology Research Search Tool
Searches across:
  - Theological Commons (Princeton / Internet Archive)
  - Google Books API
  - Open Library API
"""

import sys
import requests
import json
from urllib.parse import quote_plus

GOOGLE_BOOKS_API_KEY = "AIzaSyAGSH9Ig64Jou04KnpDG5_T29M-Jp9ODT0"
RESULTS_PER_SOURCE = 5


def search_theological_commons(query):
    """Search Princeton Theological Commons via Internet Archive API."""
    url = (
        f"https://archive.org/advancedsearch.php"
        f"?q=collection:theologicalcommons+{quote_plus(query)}"
        f"&output=json&rows={RESULTS_PER_SOURCE}&fl[]=title,creator,date,identifier,description"
    )
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        docs = r.json().get("response", {}).get("docs", [])
        results = []
        for doc in docs:
            results.append({
                "source": "Theological Commons",
                "title": doc.get("title", "Untitled"),
                "author": doc.get("creator", "Unknown"),
                "year": doc.get("date", ""),
                "description": doc.get("description", ""),
                "url": f"https://archive.org/details/{doc.get('identifier', '')}",
            })
        return results
    except Exception as e:
        return [{"source": "Theological Commons", "error": str(e)}]


def search_google_books(query):
    """Search Google Books API."""
    url = (
        f"https://www.googleapis.com/books/v1/volumes"
        f"?q={quote_plus(query)}+subject:theology"
        f"&maxResults={RESULTS_PER_SOURCE}&key={GOOGLE_BOOKS_API_KEY}"
    )
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        items = r.json().get("items", [])
        results = []
        for item in items:
            info = item.get("volumeInfo", {})
            results.append({
                "source": "Google Books",
                "title": info.get("title", "Untitled"),
                "author": ", ".join(info.get("authors", ["Unknown"])),
                "year": info.get("publishedDate", "")[:4],
                "description": info.get("description", "")[:200],
                "url": info.get("infoLink", ""),
            })
        return results
    except Exception as e:
        return [{"source": "Google Books", "error": str(e)}]


def search_open_library(query):
    """Search Open Library API."""
    url = (
        f"https://openlibrary.org/search.json"
        f"?q={quote_plus(query)}&subject=theology&limit={RESULTS_PER_SOURCE}"
    )
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        docs = r.json().get("docs", [])
        results = []
        for doc in docs:
            results.append({
                "source": "Open Library",
                "title": doc.get("title", "Untitled"),
                "author": ", ".join(doc.get("author_name", ["Unknown"])),
                "year": str(doc.get("first_publish_year", "")),
                "description": "",
                "url": f"https://openlibrary.org{doc.get('key', '')}",
            })
        return results
    except Exception as e:
        return [{"source": "Open Library", "error": str(e)}]


def display_results(results):
    """Print formatted results."""
    if not results:
        print("  No results found.")
        return
    for i, r in enumerate(results, 1):
        if "error" in r:
            print(f"  ⚠️  Error: {r['error']}")
            continue
        print(f"  {i}. {r['title']}")
        print(f"     Author: {r['author']}")
        if r.get("year"):
            print(f"     Year:   {r['year']}")
        if r.get("description"):
            desc = r["description"]
            if isinstance(desc, list):
                desc = desc[0] if desc else ""
            print(f"     Info:   {str(desc)[:150]}...")
        print(f"     Link:   {r['url']}")
        print()


def main():
    if len(sys.argv) < 2:
        print("Usage: python search.py \"your theology query\"")
        print("Example: python search.py \"doctrine of grace\"")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    print(f"\n🔍 Searching for: \"{query}\"\n")
    print("=" * 60)

    print("\n📚 THEOLOGICAL COMMONS (Princeton)")
    print("-" * 40)
    display_results(search_theological_commons(query))

    print("\n📖 GOOGLE BOOKS")
    print("-" * 40)
    display_results(search_google_books(query))

    print("\n🏛️  OPEN LIBRARY")
    print("-" * 40)
    display_results(search_open_library(query))

    print("=" * 60)
    print("Search complete.\n")


if __name__ == "__main__":
    main()
