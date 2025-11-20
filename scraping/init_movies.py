import requests
import time
import re
from movie.database import get_movies, add_movie

OMDB_API_KEY = "b05b7cb9"
OMDB_URL = "http://www.omdbapi.com/"

POPULAR_MOVIES = [
    "The Shawshank Redemption",
    "The Godfather",
    "The Dark Knight",
    "Inception",
    "Pulp Fiction",
    "Forrest Gump",
    "Interstellar",
    "Gladiator",
    "Avatar",
    "The Matrix",
    "Guardians of the Galaxy",
    "Avengers Endgame",
    "The Avengers",
    "Iron Man",
    "Captain America"
]

def normalize_title(title):
    """Lowercase and remove non-alphanumeric chars for comparison."""
    return re.sub(r'[^a-z0-9]', '', title.lower())

def scrape_movie_omdb(title):
    params = {
        "apikey": OMDB_API_KEY,
        "t": title,
        "type": "movie"
    }

    try:
        response = requests.get(OMDB_URL, params=params, timeout=5)
        data = response.json()

        if data.get("Response") == "True":
            return {
                "title": data.get("Title"),
                "year": int(data.get("Year", 0))
            }
    except Exception as e:
        print(f"Error scraping {title}: {e}")

    return None

def load_popular_movies():
    existing_movies = get_movies()
    existing_titles = {normalize_title(movie["title"]) for movie in existing_movies}

    print("Loading popular movies...")
    loaded_count = 0

    for movie_title in POPULAR_MOVIES:
        normalized_title = normalize_title(movie_title)
        if normalized_title in existing_titles:
            print(f"✓ {movie_title} already exists")
            continue

        print(f"Scraping {movie_title}...")
        movie_data = scrape_movie_omdb(movie_title)

        if movie_data:
            normalized_movie_data_title = normalize_title(movie_data["title"])
            if normalized_movie_data_title in existing_titles:
                print(f"✓ {movie_data['title']} already exists in DB")
                continue

            try:
                add_movie(movie_data["title"], movie_data["year"])
                existing_titles.add(normalized_movie_data_title)
                loaded_count += 1
                print(f"✓ Added {movie_data['title']} ({movie_data['year']})")
            except Exception as e:
                print(f"✗ Failed to add {movie_title}: {e}")
        else:
            print(f"✗ Failed to scrape {movie_title}")

        time.sleep(0.5)

    print(f"\nLoaded {loaded_count} new movies!")
