import pandas as pd
from sqlalchemy.orm import Session
from app.models.image_record import ImageRecord
import io

class CSVService:
    @staticmethod
    def generate_batch_csv(db: Session, batch_id: int) -> io.BytesIO:
        """Flattens the JSON data and generates a CSV for download."""
        records = db.query(ImageRecord).filter(ImageRecord.batch_id == batch_id).all()
        
        data_list = []
        for record in records:
            base_data = {
                "Image Name": record.filename,
                "Status": record.status,
                "Confidence Score": record.confidence_score,
                "Error": record.error_message
            }
            
            if record.extracted_data:
                base_data.update(record.extracted_data)
                
            data_list.append(base_data)
            
        df = pd.DataFrame(data_list)
        
        stream = io.BytesIO()
        df.to_csv(stream, index=False)
        stream.seek(0)
        return stream