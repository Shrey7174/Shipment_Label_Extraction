import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from app.core.config import settings
from app.schemas.extraction_schema import ShipmentData
import logging
import json
import time

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def extract_structured_data(self, ocr_text: str, retries: int = 3) -> dict:
       
        if not ocr_text or len(ocr_text.strip()) < 5:
            return {}

        prompt = f"""
        You are a logistics data extraction agent. 
        Extract the following shipping label details from the raw OCR text below. 
        If a field is not found, clearly unreadable, or you are uncertain, return null. 
        Do not guess or hallucinate data. Accuracy is your primary directive.
        
        Raw OCR Text:
        {ocr_text}
        """
        
        for attempt in range(retries):
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config=GenerationConfig(
                        response_mime_type="application/json",
                        response_schema=ShipmentData,
                        temperature=0.0  
                    )
                )
                return json.loads(response.text)
                
            except Exception as e:
                logger.warning(f"Gemini API attempt {attempt + 1} failed: {str(e)}")
                if attempt == retries - 1:
                    logger.error("LLM extraction failed completely after retries.")
                    raise RuntimeError("LLM parsing service unavailable.")
                
                time.sleep(2 ** attempt)