from pathlib import Path
from typing import Type
from momentum.models.activity import Activity
from momentum.models.split import Split
from momentum.infrastructure.db import init_db, SessionLocal
from momentum.services.activity_parser import read_csv_and_parse
from momentum.services.split_parser import read_csv_and_parse as split_reac_csv_and_parse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy import select
from momentum.models.activity import Base  # your declarative_base()

ROOT_DIR = Path(__file__).resolve().parents[1]  # SimpleAgent/
_activities_file_path = Path(ROOT_DIR / "data" / "Activities.csv")
_splits_file_path = Path(ROOT_DIR / "data" / "Splits.csv")

def persist_row(session: Session,  model_cls: Type[Base], rowdict, unique_filter=None) -> None:
    """
    Generic persistence function for any ORM model.

    Args:
        session (Session): SQLAlchemy session.
        model_cls (Base): ORM model class (e.g., Activity, Split).
        rowdict (dict): Parsed CSV row.
        unique_filter (callable, optional): 
            A function that accepts (model_cls, rowdict) and returns a SQLAlchemy filter
            to enforce idempotency. If None, row is always inserted.
    """
    stmt = None
    if unique_filter:
        stmt = select(model_cls).where(*unique_filter(rowdict))
        existing = session.execute(stmt).scalar_one_or_none()
    else:
        existing = None

    if existing is None:
        obj = model_cls.from_row_dict(rowdict)  # each model implements this
        session.add(obj)
        session.commit()
    else:
        print(f"Duplicate found for {model_cls.__tablename__} - skipping insert.")

def parser(input):

    init_db()

    with SessionLocal() as session:
        try:
            if _activities_file_path.exists():
                pass

            if _activities_file_path is not None and _activities_file_path.exists():
                for parsed in read_csv_and_parse(_activities_file_path):
                    persist_row(session, Activity, parsed, activity_unique_filter)
                    session.commit()
            if _splits_file_path is not None and _splits_file_path.exists():
                for parsed in split_reac_csv_and_parse(_splits_file_path):
                    persist_row(session, Split, parsed)
                    session.commit()
        except SQLAlchemyError as e:
            session.rollback()
            print("DB Error:", e)
        except Exception as e:
            session.rollback()
            print("Error:", e)

def activity_unique_filter(parsed: dict):
    return [
        Activity.activity_type == parsed["activity_type"],
        Activity.date == parsed["date"],
        Activity.distance_km == parsed["distance_km"],
    ]