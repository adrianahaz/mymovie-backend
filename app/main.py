from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import SessionLocal
from routers.user import router as user_router
from routers.movie import router as movie_router
from utils.movie_recommender import movie_recommender


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup code
    db = SessionLocal()
    try:
        print("Building movie recommender model...")
        movie_recommender.build_model(db)
        print("Recommender model ready")
        yield
    finally:
        db.close()

app = FastAPI(title="MyMovie API", lifespan=lifespan)

origins = [
    "http://localhost",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include routers
app.include_router(user_router)
app.include_router(movie_router)
