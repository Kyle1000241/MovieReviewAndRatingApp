from fastapi import APIRouter
from movie.database import add_movie, get_movies, get_movies_with_rating, remove_movie, edit_movie

router = APIRouter()

@router.post("/add")
def add_movie_route(title: str, year: int):
    try:
        movie_id = add_movie(title, year)
        return {"status": "success", "movie_id": movie_id}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

@router.get("/")
def list_movies():
    try:
        movies = get_movies_with_rating()
        return {"movies": movies}
    except Exception as e:
        return {"movies": [], "message": str(e)}

@router.delete("/remove/{movie_id}")
def remove_movie_route(movie_id: int):
    try:
        remove_movie(movie_id)
        return {"status": "success"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

@router.put("/edit/{movie_id}")
def edit_movie_route(movie_id: int, title: str, year: int):
    try:
        edit_movie(movie_id, title, year)
        return {"status": "success"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

@router.get("/all")
def get_all_movies_route():
    try:
        return {"movies": get_movies()}
    except Exception as e:
        return {"movies": [], "message": str(e)}


@router.get("/avg_ratings")
def get_avg_ratings():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                m.id AS movie_id,
                m.title,
                m.year,
                COALESCE(AVG(r.rating), 0) AS avg_rating
            FROM movies m
            LEFT JOIN reviews r ON m.id = r.movie_id
            GROUP BY m.id
        """)
        rows = cursor.fetchall()
        conn.close()
        return {"movies": [{"id": r[0], "title": r[1], "year": r[2], "avg_rating": r[3]} for r in rows]}
    except Exception as e:
        return {"movies": [], "message": str(e)}