import logging
from pymongo import MongoClient, errors
import certifi
from app.config import settings

logger = logging.getLogger(__name__)

mongo_client = None

def connect_mongo():
    global mongo_client
    if mongo_client is not None:
        return mongo_client
    try:
        mongo_client = MongoClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=5000,
            tls=True,
            tlsCAFile=certifi.where(),
        )
        mongo_client.admin.command('ping')
        logger.info("Connected to MongoDB successfully.")
        return mongo_client
    except errors.PyMongoError as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        mongo_client = None
        raise

def close_mongo():
    global mongo_client
    if mongo_client:
        mongo_client.close()
        logger.info("MongoDB connection closed.")
        mongo_client = None
