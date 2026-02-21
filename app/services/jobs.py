from logging import getLogger
from typing import Dict, Any, List
from bson import ObjectId
from app.services.predict import predict

logger = getLogger(__name__)

REQUIRED_EVENT_FIELDS = [
    "production_volume",
    "rain_sum",
    "temperature_mean",
    "humidity_mean",
    "wind_speed_mean",
    "month"
]

def validate_event_data(event_data: Dict[str, Any], job_id: str) -> None:
    """Validate that event_data contains all required fields.
    
    Args:
        event_data: Dictionary containing event data
        job_id: Job identifier for logging
        
    Raises:
        ValueError: If event_data is None or missing required fields
    """
    if event_data is None:
        logger.warning("No event data provided for job_id=%s", job_id)
        raise ValueError("event_data is required for prediction")
    
    missing_fields = [field for field in REQUIRED_EVENT_FIELDS if field not in event_data]
    if missing_fields:
        logger.warning(
            "Missing fields %s in event_data for job_id=%s",
            missing_fields,
            job_id
        )
        raise ValueError(f"Missing required fields in event_data: {', '.join(missing_fields)}")

def get_all_jobs(mongo_client) -> List[Dict[str, Any]]:
    """Retrieve all jobs from the database.
    
    Args:
        mongo_client: MongoDB client instance
        
    Returns:
        List of job dictionaries
    """
    jobs_collection = mongo_client['salt_valorization']['jobs']
    jobs = list(jobs_collection.find())
    
    jobs_out = []
    for job in jobs:
        job_out = {
            "_id": str(job.get("_id")),
            "title": job.get("title"),
            "description": job.get("description"),
            "status": job.get("status")
        }
        jobs_out.append(job_out)
    return jobs_out

def create_job(mongo_client, job_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new job in the database and submit for prediction.
    
    Args:
        mongo_client: MongoDB client instance
        job_dict: Job data dictionary
        
    Returns:
        Created job dictionary with _id
        
    Raises:
        ValueError: If validation fails
    """
    jobs_collection = mongo_client['salt_valorization']['jobs']
    result = jobs_collection.insert_one(job_dict)
    document_id = str(result.inserted_id)
    logger.info("Inserted job with ID: %s", document_id)
    
    # Validate and submit for prediction
    event_data = job_dict.get('eventData')
    validate_event_data(event_data, document_id) # type: ignore
    predict(document_id, event_data) # pyright: ignore[reportArgumentType]
    logger.info("Job %s submitted for prediction", document_id)
    
    job_dict['_id'] = document_id
    return job_dict

def update_job(mongo_client, job_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing job in the database.
    
    Args:
        mongo_client: MongoDB client instance
        job_id: Job identifier
        update_data: Dictionary of fields to update
        
    Returns:
        Updated job dictionary
        
    Raises:
        ValueError: If job not found
    """
    jobs_collection = mongo_client['salt_valorization']['jobs']
    result = jobs_collection.update_one(
        {"_id": ObjectId(job_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise ValueError("Job not found")
    
    updated_job = jobs_collection.find_one({"_id": ObjectId(job_id)})
    updated_job['_id'] = str(updated_job['_id'])
    return updated_job
