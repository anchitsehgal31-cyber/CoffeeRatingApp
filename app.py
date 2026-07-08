import os
import socket
import sqlite3
from contextlib import closing

from flask import Flask, g, jsonify, render_template


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


COFFEE_SEEDS = [
    (
        "Ethiopian Yirgacheffe",
        "Bright and floral with citrus sparkle, jasmine aroma, and a clean tea-like finish.",
        "/static/images/ethiopian-yirgacheffe.svg",
        125,
    ),
    (
        "Sumatra Mandheling",
        "Full-bodied and earthy with dark chocolate depth, cedar notes, and low acidity.",
        "/static/images/sumatra-mandheling.svg",
        150,
    ),
    (
        "Cold Brew Nitro",
        "Velvety cold brew infused with nitrogen for a creamy head and silky sweetness.",
        "/static/images/cold-brew-nitro.svg",
        120,
    ),
    (
        "Vanilla Latte",
        "Espresso and steamed milk layered with mellow vanilla and a soft, comforting finish.",
        "/static/images/vanilla-latte.svg",
        125,
    ),
    (
        "Mexican Chiapas",
        "Balanced cup with toasted almond, cocoa, and a gentle brown-sugar sweetness.",
        "/static/images/mexican-chiapas.svg",
        120,
    ),
    (
        "Cold Brew",
        "Slow-steeped and smooth with caramel undertones, soft acidity, and crisp refreshment.",
        "/static/images/cold-brew.svg",
        50,
    ),
    (
        "Flat White",
        "Double espresso with glossy microfoam for a rich, compact, and balanced milk coffee.",
        "/static/images/flat-white.svg",
        96,
    ),
    (
        "Cappuccino",
        "Classic espresso, steamed milk, and airy foam dusted with cocoa warmth.",
        "/static/images/cappuccino.svg",
        110,
    ),
]


def create_app():
    app = Flask(__name__)
    app.config["DATABASE"] = DATABASE

    @app.before_request
    def ensure_database():
        init_db()

    @app.teardown_appcontext
    def close_db(error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.get("/coffees")
    def coffees():
        rows = query_db(
            "SELECT id, name, description, image_url, votes FROM coffees ORDER BY id"
        )
        return jsonify([dict(row) for row in rows])

    @app.post("/vote/<int:coffee_id>")
    def vote(coffee_id):
        db = get_db()
        with closing(
            db.execute("SELECT id FROM coffees WHERE id = ?", (coffee_id,))
        ) as cursor:
            if cursor.fetchone() is None:
                return jsonify({"error": "Coffee not found."}), 404

        db.execute("UPDATE coffees SET votes = votes + 1 WHERE id = ?", (coffee_id,))
        db.commit()

        row = query_db(
            "SELECT id, name, description, image_url, votes FROM coffees WHERE id = ?",
            (coffee_id,),
            one=True,
        )
        return jsonify(dict(row))

    return app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


def query_db(query, args=(), one=False):
    with closing(get_db().execute(query, args)) as cursor:
        rows = cursor.fetchall()
    return (rows[0] if rows else None) if one else rows


def init_db():
    os.makedirs(BASE_DIR, exist_ok=True)
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS coffees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL,
            image_url TEXT NOT NULL,
            votes INTEGER NOT NULL DEFAULT 0 CHECK (votes >= 0)
        )
        """
    )

    existing_count = db.execute("SELECT COUNT(*) FROM coffees").fetchone()[0]
    if existing_count == 0:
        db.executemany(
            """
            INSERT INTO coffees (name, description, image_url, votes)
            VALUES (?, ?, ?, ?)
            """,
            COFFEE_SEEDS,
        )
    else:
        db.executemany(
            """
            UPDATE coffees
            SET description = ?, image_url = ?
            WHERE name = ?
            """,
            [(description, image_url, name) for name, description, image_url, _ in COFFEE_SEEDS],
        )
    db.commit()


app = create_app()


def find_available_port(start_port=5000):
    port = start_port
    while port < start_port + 100:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
        port += 1
    raise RuntimeError("No available local port found between 5000 and 5099.")


if __name__ == "__main__":
    selected_port = find_available_port()
    print(f"Starting Coffee Rating Application on http://127.0.0.1:{selected_port}")
    app.run(host="127.0.0.1", port=selected_port, debug=False)
