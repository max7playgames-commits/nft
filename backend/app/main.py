from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import Base, SessionLocal, engine
from app import models  # noqa: F401 — register SQLAlchemy models
from app.services.catalog_service import seed_catalog
from app.routers import health, auth, users, catalog, inventory, rewards, activity


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_catalog(db)
    yield


app = FastAPI(
    title="TON Cases API",
    version="1.0.0",
    description="Backend каталога TON Cases",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(catalog.router)
app.include_router(inventory.router)
app.include_router(rewards.router)
app.include_router(activity.router)


@app.get("/")
def root():
    return {"name": "TON Cases API", "docs": "/docs", "health": "/api/health"}
