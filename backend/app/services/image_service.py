import cv2
import logging

logger = logging.getLogger(__name__)

class ImageService:
    @staticmethod
    def preprocess_image(input_path: str, output_path: str) -> str:
        """
        Preprocesses an image to improve OCR accuracy.
        Applies grayscale and a gentle contrast boost instead of harsh binarization.
        """
        try:
            img = cv2.imread(input_path)
            if img is None:
                raise ValueError(f"OpenCV could not decode image at {input_path}")
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            alpha = 1.3  
            beta = 20    
            adjusted = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)
            
            cv2.imwrite(output_path, adjusted)
            return output_path
            
        except Exception as e:
            logger.error(f"Image preprocessing failed for {input_path}: {str(e)}")
            raise