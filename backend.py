from flask import Flask, jsonify, request



app = Flask(__name__)


books = [
    {"id": 0, "title": "Harry Potter", "author": "J.K. Rowling", "year": 1997},
    {"id": 1, "title": "The Hobbit",  "author": "J.R.R. Tolkien", "year": 1937},
    {"id": 2, "title": "1984",        "author": "George Orwell",  "year": 1949},
]


@app.get("/books/<int:index>")
def get_book(index):
    # Prüfen, ob Index gültig ist (0 <= index < Anzahl Bücher)
    if 0 <= index < len(books):
        # Erfolgreiche Antwort: wir geben das Buch als JSON zurück
        return jsonify(books[index])

    # Wenn der Index ungültig ist (z. B. /books/10), geben wir 404 zurück
    return jsonify({"error": "not found"}), 404


# -----------------------------------------------------------------------------
# start_backend():
# Diese Funktion wird vom Flet-Frontend importiert und in einen Thread gelegt.
#
# app.run():
#   - host="0.0.0.0" bedeutet: Server hört auf allen Netzwerkadressen
#   - port=5000 bedeutet: erreichbar unter http://localhost:5000
#
# Damit kann dein Flet-Frontend über HTTP auf das Backend zugreifen.
# -----------------------------------------------------------------------------
def start_backend():
    app.run(host="0.0.0.0", port=5000)



@app.post("/books")
def add_book():
    data = request.json

    if not data or "title" not in data or "author" not in data or "year" not in data:
        return jsonify({"error": "invalid data"}), 400

    new_book = {
        "id": len(books),
        "title": data["title"],
        "author": data["author"],
        "year": data["year"]
    }

    books.append(new_book)
    return jsonify(new_book), 201

