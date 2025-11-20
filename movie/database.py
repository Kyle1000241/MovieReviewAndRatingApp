import sqlite3
import os


DB_NAME = "movies.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            year INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT,
            FOREIGN KEY (movie_id) REFERENCES movies (id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def add_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()


def validate_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user is not None


def get_user_id(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username=?", (username,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None


def add_movie(title, year):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO movies (title, year) VALUES (?, ?)", (title, year))
    conn.commit()
    movie_id = cursor.lastrowid
    conn.close()
    return movie_id


def get_movies():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, year FROM movies")
    movies = cursor.fetchall()
    conn.close()
    return [{"id": m[0], "title": m[1], "year": m[2]} for m in movies]


def get_movies_with_rating():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.id, m.title, m.year, COALESCE(AVG(r.rating), 0) as avg_rating
        FROM movies m
        LEFT JOIN reviews r ON m.id = r.movie_id
        GROUP BY m.id
    """)
    movies = cursor.fetchall()
    conn.close()
    return [{"id": m[0], "title": m[1], "year": m[2], "rating": m[3]} for m in movies]


def remove_movie(movie_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
    conn.commit()
    conn.close()


def edit_movie(movie_id, title, year):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE movies SET title=?, year=? WHERE id=?", (title, year, movie_id))
    conn.commit()
    conn.close()


def add_review(movie_id, user_id, rating, comment):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO reviews (movie_id, user_id, rating, comment) VALUES (?, ?, ?, ?)",
            (movie_id, user_id, rating, comment)
        )
        conn.commit()
    except sqlite3.IntegrityError as e:
        raise ValueError(f"Failed to add review: {e}")
    finally:
        conn.close()


def get_reviews(movie_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT r.id, u.username, r.rating, r.comment
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            WHERE r.movie_id = ?
        """, (movie_id,))
        reviews = cursor.fetchall()
        return [{"id": r[0], "username": r[1], "rating": r[2], "comment": r[3]} for r in reviews]
    except Exception as e:
        print("Error fetching reviews:", e)
        return []
    finally:
        conn.close()


def remove_review(review_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
    conn.commit()
    conn.close()


def edit_review(review_id, rating, comment):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE reviews SET rating=?, comment=? WHERE id=?", (rating, comment, review_id))
    conn.commit()
    conn.close()

def get_all_reviews():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT r.id, r.movie_id, u.username, r.rating, r.comment
        FROM reviews r
        JOIN users u ON r.user_id = u.id
    """)
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "movie_id": r[1],
            "username": r[2],
            "rating": r[3],
            "comment": r[4]
        }
        for r in rows
    ]


def remove_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reviews WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))

    conn.commit()
    conn.close()

def create_avg_rating_view():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE VIEW IF NOT EXISTS movie_avg_rating AS
        SELECT 
            m.id AS movie_id,
            m.title,
            m.year,
            COALESCE(AVG(r.rating), 0) AS avg_rating
        FROM movies m
        LEFT JOIN reviews r ON m.id = r.movie_id
        GROUP BY m.id
    """)

    conn.commit()
    conn.close()

def get_movies_with_avg_rating():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM movie_avg_rating")
    rows = cursor.fetchall()
    conn.close()

    return [
        {"movie_id": r[0], "title": r[1], "year": r[2], "avg_rating": r[3]}
        for r in rows
    ]
