from sqlalchemy import Integer, String, Float, Column, Interval, Text
from momentum.models.parsable import ParsableBase
from .base import Base

class Split(Base, ParsableBase):
    """
    ORM model for an split row.
    Column names chosen to be generic and typed.
    """
    __tablename__ = "splits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), nullable=False)
    interval = Column(Integer, nullable=False)
    step_type = Column(String(255), nullable=False)  
    time_duration = Column(Interval, nullable=True)
    distance_km = Column(Float, nullable=False)
    avg_pace_sec_per_km = Column(Integer, nullable=False)
    avg_hr = Column(Float, nullable=False)
    max_hr = Column(Float, nullable=False)
    best_pace_sec_per_km = Column(Integer, nullable=True)
    total_ascent_m = Column(Float, nullable=True)
    total_descent_m = Column(Float, nullable=True)
    calories = Column(Float, nullable=True)
    raw_data = Column(Text, nullable=True)  # optional: store raw JSON or CSV row for traceability

    @classmethod
    def from_row_dict(cls, rowdict: dict):
        return cls(
            interval=int(rowdict["interval"]),
            session_id = rowdict["session_id"],
            step_type=rowdict["step_type"],
            time_duration=cls._safe(rowdict.get("time_duration")),
            distance_km=float(rowdict["distance_km"]),
            avg_pace_sec_per_km=int(rowdict["avg_pace_sec_per_km"]),
            avg_hr=float(rowdict["avg_hr"]),
            max_hr=float(rowdict["max_hr"]),
            best_pace_sec_per_km=cls._safe(rowdict.get("best_pace_sec_per_km")),
            total_ascent_m=cls._safe(rowdict.get("total_ascent_m")),
            total_descent_m=cls._safe(rowdict.get("total_descent_m")),
            calories=cls._safe(rowdict.get("calories")),
            raw_data=cls._to_json(rowdict))


    