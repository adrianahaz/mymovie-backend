from sqlalchemy import Column, Integer, String
from database import Base


class User(Base):
    __tablename__ = "tbl_users"

    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True)
    password = Column(String(255))
