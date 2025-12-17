from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from helpers.get_db import get_db
from services.movie_service import get_movie, get_movie_by_genre, get_movie_by_id
from services.click_service import record_click
from utils.security import get_current_user
from utils.movie_recommender import movie_recommender

router = APIRouter(tags=["Movies"])


@router.get("/movies")
def fetch_movies(
    page: int = Query(1, ge=1),
    limit: int = Query(15, le=50),
    db: Session = Depends(get_db)
):
    return get_movie(db, page, limit)


@router.get("/movie/genre/{genre}")
def fetch_movies_by_genre(
    genre: str,
    page: int = Query(1, ge=1),
    limit: int = Query(15, le=50),
    db: Session = Depends(get_db)
):
    return get_movie_by_genre(db, genre, page, limit)


@router.get("/movie/detail/{movie_id}")
def fetch_movie_by_id(
    movie_id: int,
    db: Session = Depends(get_db)
):
    return get_movie_by_id(db, movie_id=movie_id)


@router.get("/movie/detail/{movie_id}/click")
def record_movie_click(
    movie_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    record_click(db, current_user.id, movie_id)
    return {"message": "movie clicked"}


@router.get("/movie/recommendations")
def get_movie_recommendations(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    movies = movie_recommender.recommend(
        db=db,
        user_id=current_user.id,
        limit=limit
    )

    return {
        "user_id": current_user.id,
        "total": len(movies),
        "data": movies
    }
