from fastapi import FastAPI
import logging
from app.database.mongo import connect_mongo, close_mongo
from contextlib import asynccontextmanager
from app.routes.job import router as job_router

# Configure logging to ensure logs show up in Docker
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        mongo_client = connect_mongo()
        app.state.mongo_client = mongo_client
    except Exception:
        app.state.mongo_client = None
    yield
    close_mongo()

app = FastAPI(lifespan=lifespan)
app.include_router(job_router)

@app.get("/health")
def read_root():
    return {"message": "Salt Waste Valorization API is running!"}
