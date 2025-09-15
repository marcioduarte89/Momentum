from sqlalchemy.orm import declarative_base
import json
import pandas as pd

Base = declarative_base()

class ParsableBase():
    """Abstract base class for parsing CSV rows into dicts."""

    @classmethod
    def from_row_dict(cls, rowdict: dict):
        "Convert a CSV row dict into a model instance"
        raise NotImplementedError

    @staticmethod
    def _safe(value):
        """Helper to convert NaN to None."""
        return None if pd.isna(value) else value
    
    @staticmethod
    def _to_json(rowdict: dict) -> str:
        """Store raw row as JSON for traceability."""
        return json.dumps(
            {k: (None if pd.isna(v) else v) for k, v in rowdict.items()},
            default=str
        )