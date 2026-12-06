import sqlite3
import json
import os
DB_FILE = os.path.join("data", "games.db")
DEFAULT_GAMES = [    
    {"title": "Cyberpunk 2077", "tags": ["RPG", "Action", "Open World", "Sci-Fi", "Story"], "rating":8.5 },
    {"title": "The Witcher 3: Wild Hunt", "tags": ["RPG", "Action", "Open World", "Fantasy", "Story"], "rating": 9.3 },
    {"title": "Counter-Strike 2", "tags": ["Shooter", "Multiplayer", "Competitive","Tactical"], "rating": 8.3 },
    {"title": "Red Dead Redemption 2", "tags": ["Open World", "Action", "Story","Western","Realism"],"rating": 9.7 },
    {"title": "GTA V", "tags": ["Open World","Action", "Multiplayer","Crime","Cars",] ,"rating": 9.0 },
    {"title": "Portal 2", "tags": ["Puzzle", "Sci-fi", "Story", "Co-op","Action" ],"rating": 9.4 },
    {"title": "Elden Ring", "tags":["RPG", "Open World", "Fantasy", "Hardcore", "Action"],"rating": 9.3},
    {"title": "Stardew Valley", "tags":["Simulation", "Indie", "Open World","Relaxing","Farm"], "rating": 9.1},
]
def _get_connection():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    conn = sqlite3.connect(DB_FILE, timeout=20)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def _init_db():
    conn = _get_connection()
    try:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT UNIQUE NOT NULL,
                    tags TEXT NOT NULL,
                    rating REAL NOT NULL
                )
            """)
            count = conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
            if count == 0:
                for game in DEFAULT_GAMES:
                    conn.execute(
                        "INSERT INTO games (title, tags, rating) VALUES (?, ?, ?)",
                        (game["title"], json.dumps(game["tags"], ensure_ascii=False), game["rating"])
                    )
    finally:
        conn.close()

def load_games():
    _init_db()
    conn = _get_connection()
    try:
        rows = conn.execute("SELECT title, tags, rating FROM games").fetchall()
        return [
            {"title": row[0], "tags": json.loads(row[1]), "rating": row[2]}
            for row in rows
        ]
    finally:
        conn.close()

def save_games(db):
    conn = _get_connection()
    try:
        with conn:
            for game in db:
                conn.execute(
                    """
                    INSERT INTO games (title, tags, rating)
                    VALUES (?, ?, ?)
                    ON CONFLICT(title) DO UPDATE SET
                        tags = excluded.tags,
                        rating = excluded.rating
                    """,
                    (game["title"], json.dumps(game["tags"], ensure_ascii=False), game["rating"])
                )
    finally:
        conn.close()
        
def get_stats():
        _init_db()
        conn =  _get_connection()
        try:
            row = conn.execute("SELECT COUNT(*),AVG (rating) FROM games").fetchone()
            count = row[0]
            avg_rating = round(row[1], 2) if row[1] is not None else 0.0
            return count, avg_rating
        finally:
            conn.close()

def delete_game(title):
    _init_db()
    conn = _get_connection()
    try:
        with conn:
            cursor = conn.execute("DELETE FROM games WHERE title = ?", (title,))
            return cursor. rowcount > 0
    finally:
        conn.close()