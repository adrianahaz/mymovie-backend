from sqlalchemy.orm import Session
from models.click_history import ClickHistory


def record_click(db: Session, user_id: int, movie_id: int):
    click = ClickHistory(
        user_id=user_id,
        movie_id=movie_id
    )

    db.add(click)
    db.commit()
    db.refresh(click)

    return click
