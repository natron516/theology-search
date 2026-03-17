from flask import Flask, render_template, request, jsonify
import requests
from urllib.parse import quote_plus

app = Flask(__name__)

GOOGLE_BOOKS_API_KEY = "AIzaSyAGSH9Ig64Jou04KnpDG5_T29M-Jp9ODT0"
RESULTS_PER_SOURCE = 8


def search_theological_commons(query):
    url = (
        f"https://archive.org/advancedsearch.php"
        f"?q=collection:theologicalcommons+{quote_plus(query)}"
        f"&output=json&rows={RESULTS_PER_SOURCE}&fl[]=title,creator,date,identifier,description"
    )
    try:
        r = requests.get(url, timeout=10)
        docs = r.json().get("response", {}).get("docs", [])
        results = []
        for doc in docs:
            desc = doc.get("description", "")
            if isinstance(desc, list):
                desc = desc[0] if desc else ""
            results.append({
                "source": "Theological Commons",
                "icon": "🏛️",
                "title": doc.get("title", "Untitled"),
                "author": doc.get("creator", "Unknown"),
                "year": str(doc.get("date", ""))[:4],
                "description": str(desc)[:200],
                "url": f"https://archive.org/details/{doc.get('identifier', '')}",
            })
        return results
    except Exception as e:
        return []


def search_google_books(query):
    url = (
        f"https://www.googleapis.com/books/v1/volumes"
        f"?q={quote_plus(query)}+subject:theology"
        f"&maxResults={RESULTS_PER_SOURCE}&key={GOOGLE_BOOKS_API_KEY}"
    )
    try:
        r = requests.get(url, timeout=10)
        items = r.json().get("items", [])
        results = []
        for item in items:
            info = item.get("volumeInfo", {})
            results.append({
                "source": "Google Books",
                "icon": "📖",
                "title": info.get("title", "Untitled"),
                "author": ", ".join(info.get("authors", ["Unknown"])),
                "year": info.get("publishedDate", "")[:4],
                "description": info.get("description", "")[:200],
                "url": info.get("infoLink", ""),
            })
        return results
    except Exception as e:
        return []


def search_open_library(query):
    url = (
        f"https://openlibrary.org/search.json"
        f"?q={quote_plus(query)}&subject=theology&limit={RESULTS_PER_SOURCE}"
    )
    try:
        r = requests.get(url, timeout=10)
        docs = r.json().get("docs", [])
        results = []
        for doc in docs:
            results.append({
                "source": "Open Library",
                "icon": "📚",
                "title": doc.get("title", "Untitled"),
                "author": ", ".join(doc.get("author_name", ["Unknown"])),
                "year": str(doc.get("first_publish_year", "")),
                "description": "",
                "url": f"https://openlibrary.org{doc.get('key', '')}",
            })
        return results
    except Exception as e:
        return []


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "No query provided"}), 400

    results = {
        "query": query,
        "theological_commons": search_theological_commons(query),
        "google_books": search_google_books(query),
        "open_library": search_open_library(query),
    }
    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True)
