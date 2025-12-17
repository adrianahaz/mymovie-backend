from sqlalchemy.orm import Session
from models.movie import Movie


def get_movie(db: Session, page: int = 1, limit: int = 15):
    offset = (page - 1) * limit

    movies = (
        db.query(
            Movie.id,
            Movie.title,
            Movie.poster
        )
        .order_by(Movie.id)
        .offset(offset)
        .limit(limit)
        .all()
    )

    total = db.query(Movie).count()

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "data": [
            {
                "id": m.id,
                "title": m.title,
                "poster": m.poster
            }
            for m in movies
        ]
    }


def get_movie_by_genre(
        db: Session,
        genre: str,
        page: int = 1,
        limit: int = 15
):
    offset = (page - 1) * limit

    query = db.query(Movie).filter(
        Movie.genre.ilike(f"%{genre}%")
    )

    total = query.count()

    movies = (
        query
        .order_by(Movie.id)
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "genre": genre,
        "page": page,
        "limit": limit,
        "total": total,
        "data": movies
    }


def get_movie_by_id(db: Session, movie_id: int):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    return movie
