from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Index, Numeric, SmallInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Observation(Base):
    __tablename__ = "observations"

    id: Mapped[int] = mapped_column(primary_key=True)
    season: Mapped[str] = mapped_column(String(3), nullable=False)
    year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    sst_total: Mapped[Optional[float]] = mapped_column(Numeric(5, 2), nullable=True)
    oni: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    source: Mapped[str] = mapped_column(String(100), nullable=False)
    source_url: Mapped[str] = mapped_column(String(255), nullable=False)
    extraction_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        UniqueConstraint("season", "year", name="uq_observation_season_year"),
        Index("ix_observations_period_start", "period_start"),
    )

    def __repr__(self) -> str:
        return f"<Observation {self.season} {self.year} ONI={self.oni}>"
