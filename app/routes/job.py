from fastapi import APIRouter, HTTPException, Request
from app.schemas.job import Job, JobUpdate
from typing import List

from app.services import jobs as job_service

router = APIRouter()

@router.get("/jobs", response_model=List[Job])
def get_jobs(request: Request):
    """Get all jobs."""
    mongo_client = request.app.state.mongo_client
    if mongo_client is None:
        raise HTTPException(status_code=500, detail="Database not connected")
    
    return job_service.get_all_jobs(mongo_client)

@router.post("/jobs", response_model=Job)
def submit_job(job: Job, request: Request):
    """Create a new job and submit for prediction."""
    mongo_client = request.app.state.mongo_client
    if mongo_client is None:
        raise HTTPException(status_code=500, detail="Database not connected")
    
    job_dict = job.model_dump(exclude_unset=True)
    
    try:
        return job_service.create_job(mongo_client, job_dict)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/jobs/{job_id}", response_model=Job)
def update_job(job_id: str, job_update: JobUpdate, request: Request):
    """Update an existing job."""
    mongo_client = request.app.state.mongo_client
    if mongo_client is None:
        raise HTTPException(status_code=500, detail="Database not connected")
    
    update_data = {k: v for k, v in job_update.model_dump().items() if v is not None}
    
    try:
        return job_service.update_job(mongo_client, job_id, update_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
