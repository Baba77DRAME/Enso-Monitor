from typing import List
from pydantic import BaseModel
from .observation import ObservationOut


class EpisodeSummary(BaseModel):
    id: int
    type: str
    start_season: str
    start_year: int
    end_season: str
    end_year: int
    duration: int
    peak_oni: float
    peak_season: str
    peak_year: int


class EpisodeDetail(EpisodeSummary):
    observations: List[ObservationOut]
