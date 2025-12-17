from sqlalchemy.orm import Session
from collections import Counter

from models.movie import Movie
from models.click_history import ClickHistory
from ai.tfidf_model import TfIdfMovieModel


class MovieRecommender:
    def __init__(self):
        self.tfidf_model = TfIdfMovieModel()
        self.is_ready = False

    def build_model(self, db: Session):
        """
        Build TF-IDF model from all movies
        """
        movies = db.query(Movie).all()
        if not movies:
            return

        self.tfidf_model.build(movies)
        self.is_ready = True

    def _get_user_clicks(self, db: Session, user_id: int):
        return (
            db.query(ClickHistory)
            .filter(ClickHistory.user_id == user_id)
            .order_by(ClickHistory.clicked_at.desc())
            .all()
        )

    def _baseline_recommendation(self, db: Session, limit: int):
        """
        Fallback: ambil movie paling sering diklik global
        """
        movies = db.query(Movie).limit(limit).all()
        return movies

    def recommend(self, db: Session, user_id: int, limit: int = 5):
        clicks = self._get_user_clicks(db, user_id)

        # user baru / data belum cukup
        if len(clicks) < 3 or not self.is_ready:
            return self._baseline_recommendation(db, limit)

        # ambil movie terakhir yang diklik
        seed_movie_id = clicks[0].movie_id

        similar_ids = self.tfidf_model.get_similiar_movies(
            seed_movie_id,
            top_n=limit + 5  # buffer
        )

        if not similar_ids:
            return self._baseline_recommendation(db, limit)

        # exclude movie yang sudah diklik
        clicked_movie_ids = {click.movie_id for click in clicks}

        filtered_ids = [
            mid for mid in similar_ids if mid not in clicked_movie_ids
        ][:limit]

        if not filtered_ids:
            return self._baseline_recommendation(db, limit)

        movies = (
            db.query(Movie)
            .filter(Movie.id.in_(filtered_ids))
            .all()
        )

        return movies
