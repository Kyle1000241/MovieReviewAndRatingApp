from fastapi import APIRouter
from movie.database import (
    add_review,
    get_reviews,
    remove_review,
    edit_review,
    get_movies,
    get_user_id,
    get_all_reviews
)

router = APIRouter()


def movie_exists(movie_id: int) -> bool:
    movies = get_movies()
    return any(m["id"] == movie_id for m in movies)

@router.get("/all")
def get_all_reviews_route():
    return {"reviews": get_all_reviews()}


@router.post("/add")
def add_review_route(movie_id: int, username: str, rating: int, comment: str = ""):
    if not movie_exists(movie_id):
        return {"status": "failed", "message": "Movie does not exist"}

    if rating < 1 or rating > 5:
        return {"status": "failed", "message": "Rating must be 1-5"}

    user_id = get_user_id(username)
    if not user_id:
        return {"status": "failed", "message": "User does not exist"}

    try:
        add_review(movie_id, user_id, rating, comment)
        return {"status": "success"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

@router.get("/{movie_id}")
def get_reviews_route(movie_id: int):
    try:
        reviews = get_reviews(movie_id)
        return {"reviews": reviews}
    except Exception as e:
        return {"reviews": [], "message": str(e)}


@router.delete("/remove/{review_id}")
def remove_review_route(review_id: int):
    try:
        remove_review(review_id)
        return {"status": "success"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

@router.put("/edit/{review_id}")
def edit_review_route(review_id: int, rating: int, comment: str):
    try:
        edit_review(review_id, rating, comment)
        return {"status": "success"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}
