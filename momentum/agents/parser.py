from pathlib import Path
from momentum.models.activity import Activity
from momentum.infrastructure.db import init_db, SessionLocal
from momentum.services.activity_parser import read_csv_and_parse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy import select

ROOT_DIR = Path(__file__).resolve().parents[1]  # SimpleAgent/
_activities_file_path = ROOT_DIR / "data" / "Activities.csv"
_splits_file_path = ROOT_DIR / "data" / "splits.csv"

def persist_activity_row(session : Session, rowdict):
    """
    Persist a parsed row into DB.
    For PoC we simply insert. For production you might deduplicate by unique constraint
    (e.g., activity_type + date + distance) or add a UUID from your source.
    """
    query_statement = select(Activity).where(Activity.activity_type == rowdict["activity_type"],
                           Activity.date == rowdict["date"],
                           Activity.distance_km == rowdict["distance_km"])

    exiting = session.execute(query_statement).scalar_one_or_none()

    if exiting is None:
        a = Activity(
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
            raw_data = rowdict.get("raw_data"),
        )
        session.add(a)
    else:
        print(f"Duplicate found for {rowdict['activity_type']} and {rowdict['date']} - skipping insert.")

def persist_split_row(session : Session, rowdict):

    query_statement = select(Activity).where(Activity.activity_type == rowdict["activity_type"],
                           Activity.date == rowdict["date"],
                           Activity.distance_km == rowdict["distance_km"])

    exiting = session.execute(query_statement).scalar_one_or_none()

    if exiting is None:
        a = Activity(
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
            raw_data = rowdict.get("raw_data"),
        )
        session.add(a)
    else:
        print(f"Duplicate found for {rowdict['activity_type']} and {rowdict['date']} - skipping insert.")

def parser(input):

    init_db()

    with SessionLocal() as session:
        try:
            if _activities_file_path is not None:
                for parsed in read_csv_and_parse(_activities_file_path):
                    persist_activity_row(session, parsed)
                    session.commit()
            if _splits_file_path is not None:
                for parsed in read_csv_and_parse(_activities_file_path):
                    persist_activity_row(session, parsed)
                    session.commit()
        except SQLAlchemyError as e:
            session.rollback()
            print("DB Error:", e)
        except Exception as e:
            session.rollback()
            print("Error:", e)