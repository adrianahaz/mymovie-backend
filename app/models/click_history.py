from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base


class ClickHistory(Base):
    __tablename__ = "tbl_click_history"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("tbl_users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    movie_id = Column(
        Integer,
        ForeignKey("tbl_movies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    clicked_at = Column(DateTime(timezone=True), server_default=func.now())
