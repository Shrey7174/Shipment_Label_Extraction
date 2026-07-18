import easyocr
import logging

logger = logging.getLogger(__name__)

class OCRService:
    def __init__(self):
        logger.info("Initializing EasyOCR reader (CPU mode)...")
        self.reader = easyocr.Reader(['en'], gpu=False)

    def extract_text(self, image_path: str) -> tuple[str, float]:
        """
        Extracts text from an image and calculates a composite confidence score.
        Returns: (concatenated_text, average_confidence)
        """
        try:
            results = self.reader.readtext(image_path)
            
            if not results:
                return "", 0.0

            text_blocks = []
            confidences = []

            for (bbox, text, prob) in results:
                text_blocks.append(text)
                confidences.append(prob)

            concatenated_text = " ".join(text_blocks)
            
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

            return concatenated_text, avg_confidence
            
        except Exception as e:
            logger.error(f"OCR extraction failed for {image_path}: {str(e)}")
            raise