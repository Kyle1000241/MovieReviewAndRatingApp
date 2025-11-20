from fastapi import FastAPI
from movie.database import create_tables, add_user, get_user_id
from routers import movies, reviews, users
from scraping.init_movies import load_popular_movies

app = FastAPI(title="Movie Reviews API")

create_tables()

app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(movies.router, prefix="/movies", tags=["Movies"])
app.include_router(reviews.router, prefix="/reviews", tags=["Reviews"])

@app.on_event("startup")
def startup_event():
    print("Starting up...")

    load_popular_movies()

    DEFAULT_USERNAME = "admin"
    DEFAULT_PASSWORD = "admin123"
    if not get_user_id(DEFAULT_USERNAME):
        add_user(DEFAULT_USERNAME, DEFAULT_PASSWORD)
        print(f"Default user '{DEFAULT_USERNAME}' created.")
    else:
        print(f"Default user '{DEFAULT_USERNAME}' already exists.")

    print("Startup complete!")

