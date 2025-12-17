import os
import sys
import time
import requests
from sqlalchemy.orm import Session
from dotenv import load_dotenv


from app.database import SessionLocal
from app.models.movie import Movie

load_dotenv()

OMDB_API_KEY = os.getenv("OMDB_API_KEY")
BASE_URL = "http://www.omdbapi.com/"

MAX_MOVIES = 300
REQUEST_DELAY = 1.2  # seconds

SEARCH_KEYWORDS = [
    "action", "marvel", "dc", "love", "war",
    "space", "future", "robot", "crime", "drama"
]


def print_progress(current, total, requests_count, keyword, page, bar_length=25):
    progress = current / total
    filled = int(bar_length * progress)
    bar = "█" * filled + "░" * (bar_length - filled)

    sys.stdout.write(
        f"\r[{bar}] {current}/{total} "
        f"| req: {requests_count} "
        f"| keyword: '{keyword}' "
        f"| page: {page}   "
    )
    sys.stdout.flush()


def movie_exists(db: Session, imdb_id: str) -> bool:
    return db.query(Movie).filter(Movie.imdb_id == imdb_id).first() is not None


def fetch_movie_detail(imdb_id: str):
    params = {
        "apikey": OMDB_API_KEY,
        "i": imdb_id,
        "plot": "full"
    }

    res = requests.get(BASE_URL, params=params, timeout=10)
    return res.json() if res.status_code == 200 else None


def run_seed():
    db = SessionLocal()
    inserted = 0
    requests_count = 0

    try:
        for keyword in SEARCH_KEYWORDS:
            for page in range(1, 11):
                if inserted >= MAX_MOVIES:
                    break

                params = {
                    "apikey": OMDB_API_KEY,
                    "s": keyword,
                    "type": "movie",
                    "page": page
                }

                res = requests.get(BASE_URL, params=params, timeout=10)
                requests_count += 1
                data = res.json()

                if data.get("Response") != "True":
                    break

                for item in data.get("Search", []):
                    if inserted >= MAX_MOVIES:
                        break

                    imdb_id = item.get("imdbID")

                    if movie_exists(db, imdb_id):
                        continue

                    detail = fetch_movie_detail(imdb_id)
                    requests_count += 1
                    time.sleep(REQUEST_DELAY)

                    if not detail or detail.get("Response") != "True":
                        continue

                    movie = Movie(
                        imdb_id=imdb_id,
                        title=detail.get("Title"),
                        year=detail.get("Year"),
                        genre=detail.get("Genre"),
                        actors=detail.get("Actors"),
                        director=detail.get("Director"),
                        plot=detail.get("Plot"),
                        imdb_rating=detail.get("imdbRating"),
                        imdb_votes=detail.get("imdbVotes"),
                        poster=detail.get("Poster"),
                    )

                    db.add(movie)
                    db.commit()

                    inserted += 1

                    print_progress(
                        inserted,
                        MAX_MOVIES,
                        requests_count,
                        keyword,
                        page
                    )

        print("\nSeeding completed.")
        print(f"Total movies inserted: {inserted}")
        print(f"Total API requests made: {requests_count}")

    except Exception as e:
        db.rollback()
        print(f"\nError occurred: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
