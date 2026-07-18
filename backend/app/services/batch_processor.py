from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.batch import Batch
from app.models.image_record import ImageRecord
from app.services.image_service import ImageService
from app.services.ocr_service import OCRService
from app.services.llm_service import LLMService
import logging
import os

logger = logging.getLogger(__name__)

ocr_service = OCRService()
llm_service = LLMService()

def process_batch_background(batch_id: int):
    """
    Runs as a FastAPI Background Task. 
    Creates a new DB session since it runs in a separate thread.
    """
    db: Session = SessionLocal()
    try:
        batch = db.query(Batch).filter(Batch.id == batch_id).first()
        if not batch:
            return

        batch.status = "PROCESSING"
        db.commit()

        images = db.query(ImageRecord).filter(ImageRecord.batch_id == batch_id).all()

        for image in images:
            image.status = "PROCESSING"
            db.commit()
            
            input_path = f"uploads/{image.filename}"
            processed_path = f"uploads/processed_{image.filename}"

            try:
                ImageService.preprocess_image(input_path, processed_path)
                
                ocr_text, confidence = ocr_service.extract_text(processed_path)
                image.confidence_score = round(confidence, 2)

                if not ocr_text:
                    image.status = "NO_PARCEL"
                elif confidence < 0.3:
                    image.status = "LOW_CONFIDENCE"
                else:
                    extracted_data = llm_service.extract_structured_data(ocr_text)
                    image.extracted_data = extracted_data
                    
                    if not any(extracted_data.values()):
                        image.status = "LABEL_UNREADABLE"
                    else:
                        image.status = "SUCCESS"

            except Exception as e:
                logger.error(f"Failed processing image {image.id}: {str(e)}")
                image.status = "PROCESSING_ERROR"
                image.error_message = str(e)
            
            finally:
                db.commit()
                if os.path.exists(input_path): os.remove(input_path)
                if os.path.exists(processed_path): os.remove(processed_path)

        batch.status = "COMPLETED"
        db.commit()

    except Exception as e:
        logger.error(f"Batch {batch_id} failed: {str(e)}")
        if batch:
            batch.status = "FAILED"
            db.commit()
    finally:
        db.close()