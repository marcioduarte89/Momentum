from sqlalchemy.orm import declarative_base
from sqlalchemy import Integer, String, Float, DateTime, Column, Interval, Text, UniqueConstraint

Base = declarative_base()
class Split(Base):
    """
    ORM model for an split row.
    Column names chosen to be generic and typed.
    """
    __tablename__ = "splits"

    id = Column(Integer, primary_key=True, autoincrement=True)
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

    