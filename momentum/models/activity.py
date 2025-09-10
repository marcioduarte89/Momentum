from sqlalchemy.orm import declarative_base
from sqlalchemy import Integer, String, Float, DateTime, Column, Interval, Text, UniqueConstraint

Base = declarative_base()

class Activity(Base):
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

    