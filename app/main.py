from fastapi import FastAPI
from .database import engine, Base
from .routers import tasks
from contextlib import asynccontextmanager

# Create tables on startup
# In production, use Alembic. For this task, strictly simpler approach.
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="Task Management Microservice",
    description="A production-ready FastAPI (Python) microservice for managing tasks.",
    lifespan=lifespan
)

app.include_router(tasks.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/")
def root():
    return {"message": "Welcome to Task Management API"}
