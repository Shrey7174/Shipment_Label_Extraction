from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models.batch import Batch
from app.models.image_record import ImageRecord
from app.schemas.batch_schema import BatchResponse
from app.services.batch_processor import process_batch_background
from app.services.csv_service import CSVService
import os
import shutil
import uuid

router = APIRouter()

@router.post("/", response_model=BatchResponse)
async def create_batch(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Uploads a batch of images and triggers background processing."""
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    new_batch = Batch(total_images=len(files), status="PENDING")
    db.add(new_batch)
    db.commit()
    db.refresh(new_batch)

    os.makedirs("uploads", exist_ok=True)

    for file in files:
        safe_filename = f"{uuid.uuid4().hex[:8]}_{file.filename}"
        file_path = f"uploads/{safe_filename}"
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        img_record = ImageRecord(batch_id=new_batch.id, filename=safe_filename)
        db.add(img_record)
    
    db.commit()

    background_tasks.add_task(process_batch_background, new_batch.id)

    return new_batch

@router.get("/{batch_id}", response_model=BatchResponse)
def get_batch_status(batch_id: int, db: Session = Depends(get_db)):
    """Used by the frontend to poll for progress."""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    return batch

@router.get("/{batch_id}/download")
def download_csv(batch_id: int, db: Session = Depends(get_db)):
    """Generates and returns the final CSV."""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    csv_stream = CSVService.generate_batch_csv(db, batch_id)
    
    return StreamingResponse(
        csv_stream, 
        media_type="text/csv", 
        headers={"Content-Disposition": f"attachment; filename=batch_{batch_id}_results.csv"}
    )