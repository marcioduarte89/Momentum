from sqlalchemy import Integer, String, Float, DateTime, Column, Interval, Text, UniqueConstraint
from momentum.models.parsable import ParsableBase
from .base import Base

class Activity(Base, ParsableBase):
    """
    ORM model for an activity row.
    Column names chosen to be generic and typed.
    """
    __tablename__ = "activities"
    __table_args__ = (
        UniqueConstraint("activity_type", "date", name="uq_activity_unique"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    activity_type = Column(String(100), nullable=True)
    date = Column(DateTime, nullable=True)           # parsed datetime
    title = Column(String(255), nullable=True)
    distance_km = Column(Float, nullable=True)       # distance converted to kilometers
    calories = Column(Float, nullable=True)
    time_duration = Column(Interval, nullable=True)  # duration as interval
    avg_hr = Column(Float, nullable=True)
    max_hr = Column(Float, nullable=True)
    avg_pace_sec_per_km = Column(Integer, nullable=True)  # pace stored in seconds per km
    best_pace_sec_per_km = Column(Integer, nullable=True)
    total_ascent_m = Column(Float, nullable=True)
    total_descent_m = Column(Float, nullable=True)
    moving_time = Column(Interval, nullable=True)
    elapsed_time = Column(Interval, nullable=True)
    raw_data = Column(Text, nullable=True)  # optional: store raw JSON or CSV row for traceability

    @classmethod
    def from_row_dict(cls, rowdict: dict):
        return cls(
            activity_type = rowdict.get("activity_type"),
            date = rowdict.get("date"),
            title = rowdict.get("title"),
            distance_km = rowdict.get("distance_km"),
            calories = rowdict.get("calories"),
            time_duration = rowdict.get("time_duration"),
            avg_hr = rowdict.get("avg_hr"),
            max_hr = rowdict.get("max_hr"),
            avg_pace_sec_per_km = rowdict.get("avg_pace_sec_per_km"),
            best_pace_sec_per_km = rowdict.get("best_pace_sec_per_km"),
            total_ascent_m = rowdict.get("total_ascent_m"),
            total_descent_m = rowdict.get("total_descent_m"),
            moving_time = rowdict.get("moving_time"),
            elapsed_time = rowdict.get("elapsed_time"),
            raw_data = rowdict.get("raw_data"))
    