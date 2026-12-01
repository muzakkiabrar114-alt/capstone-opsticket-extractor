from typing import Literal 
from pydantic import BaseModel, Field 
class TicketOutput(BaseModel): 
    kategori: Literal["kendala_operasional", "permintaan_data", "keluhan_layanan", "lainnya"] 
    prioritas: Literal["rendah", "sedang", "tinggi"] 
    ringkasan: str = Field(..., min_length=5, max_length=150) 
    entitas_anonim: list[str] = Field(default_factory=list) 
