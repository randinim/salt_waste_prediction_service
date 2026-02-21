from pydantic import BaseModel, Field
from typing import Optional

class Job(BaseModel):
    id: Optional[str] = Field(None, alias="_id", description="MongoDB ObjectId")
    title: str = Field(..., description="Job title")
    description: Optional[str] = Field(None, description="Job description")
    status: Optional[str] = Field("submitted", description="Job status")
    eventData: dict = Field(..., description="Event data for prediction")

    class Config:
        allow_population_by_field_name = True
        json_encoders = {
            # Add custom encoder if needed
        }

class JobUpdate(BaseModel):
    title: Optional[str] = Field(None, description="Job title")
    description: Optional[str] = Field(None, description="Job description")
    status: Optional[str] = Field(None, description="Job status")
