from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class TfIdfMovieModel:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=5000
        )
        self.movie_ids = []
        self.tfidf_matrix = None

    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        return text.replace(",", "").lower().strip()

    def build(self, movies):
        documents = []
        self.movie_ids = []

        for movie in movies:
            genre = self._clean_text(movie.genre)
            actors = self._clean_text(movie.actors)
            director = self._clean_text(movie.director)

            content = f"{genre} {actors} {director}"
            documents.append(content)
            self.movie_ids.append(movie.id)

        self.tfidf_matrix = self.vectorizer.fit_transform(documents)

    def get_similiar_movies(self, movie_id: int, top_n: int = 5):
        if self.tfidf_matrix is None:
            return []

        try:
            idx = self.movie_ids.index(movie_id)
        except ValueError:
            return []

        cosine_sim = cosine_similarity(
            self.tfidf_matrix[idx:idx + 1],
            self.tfidf_matrix
        ).flatten()

        similar_indices = np.argsort(cosine_sim)[::-1]

        # exclude movie itself
        similar_indices = [
            i for i in similar_indices if self.movie_ids[i] != movie_id
        ]

        return [self.movie_ids[i] for i in similar_indices[:top_n]]
