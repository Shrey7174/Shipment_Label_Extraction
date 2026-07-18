from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.schemas.extraction_schema import ExtractedResult

class ImageRecordResponse(BaseModel):
    id: int
    filename: str
    status: str
    extracted_data: Optional[dict] = None
    confidence_score: Optional[float] = None
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True  

class BatchResponse(BaseModel):
    id: int
    status: str
    total_images: int
    created_at: datetime
    images: List[ImageRecordResponse] = []

    class Config:
        from_attributes = True