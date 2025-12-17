from sqlalchemy import Column, Integer, String, Text, DateTime, DECIMAL
from sqlalchemy.sql import func
from database import Base


class Movie(Base):
    __tablename__ = "tbl_movies"

    id = Column(Integer, primary_key=True)

    imdb_id = Column(String(20), unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    year = Column(String(10))

    genre = Column(String(255))
    actors = Column(Text)
    director = Column(String(255))

    plot = Column(Text)

    imdb_rating = Column(DECIMAL(3, 1))
    imdb_votes = Column(Integer)

    poster = Column(String(500))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
