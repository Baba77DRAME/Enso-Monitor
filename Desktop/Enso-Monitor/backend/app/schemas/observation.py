from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class ObservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    season: str
    year: int
    period_start: date
    sst_total: Optional[float]
    oni: float
    source: str


class ObservationPage(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[ObservationOut]
