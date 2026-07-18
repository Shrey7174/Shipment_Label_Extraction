from pydantic import BaseModel, Field
from typing import Optional

class ShipmentData(BaseModel):
    """
    This schema is passed to Gemini Flash to enforce structured extraction.
    It defines exactly what fields we want to pull from the OCR text.
    """
    tracking_number: Optional[str] = Field(description="The AWB, Tracking Number, or LR number")
    courier_name: Optional[str] = Field(description="The name of the logistics partner (e.g., Delhivery, BlueDart)")
    weight: Optional[str] = Field(description="The weight of the parcel, including units if present")
    dimensions: Optional[str] = Field(description="The L x W x H dimensions, including units if present")
    shipment_reference: Optional[str] = Field(description="Order ID or Reference Number")

class ExtractedResult(BaseModel):
    status: str
    confidence_score: float
    data: Optional[ShipmentData] = None
    error_message: Optional[str] = None