"""
CSV parsing utilities.

Key points & non-trivial parts are documented inline:
- normalizes column names so the CSV can have slightly different headers
- robust parsing of dates (dateutil)
- robust parsing of durations (H:M:S or M:S)
- pace parsing (e.g., "4:35" as min:sec per km)
- distance normalization (assumes the CSV distance is in KM; if in miles detect by heuristics)
"""

from typing import Dict, Any
from pathlib import Path
import pandas as pd
from dateutil import parser as dt_parser
import re
from datetime import timedelta
import json
from momentum.services.generic_parsing import parse_numeric, parse_duration_to_timedelta, pace_to_seconds_per_km

# map keys we expect (lowercased, stripped) to canonical names
CANONICAL = {
    "activity type": "activity_type",
    "date": "date",
    "title": "title",
    "distance": "distance",
    "calories": "calories",
    "time": "time_duration",
    "avg hr": "avg_hr",
    "max hr": "max_hr",
    "avg pace": "avg_pace",
    "best pace": "best_pace",
    "total ascent": "total_ascent",
    "total descent": "total_descent",
    "moving time": "moving_time",
    "elapsed time": "elapsed_time",
    # support some other names if present
    "avg pace best pace": "avg_best_pace_combined",  # some CSVs combine columns accidentally
}
    
def parse_row_to_dict(row: Dict[str, Any]) -> Dict[str, Any]:
    """
    Input row: mapping from original column header to raw value.
    Output: dict ready to map to ORM fields.
    """
    # Normalize keys to canonical mapping
    normalized = {}
    for k, v in row.items():
        k_norm = " ".join(str(k).lower().strip().split())
        canonical = CANONICAL.get(k_norm)
        if canonical is None:
            # try to match by prefix: e.g., "avg pace best pace" could be "avg pace"
            for kk in CANONICAL:
                if kk in k_norm:
                    canonical = CANONICAL[kk]
                    break
        if canonical is None:
            # unknown column -> store under original normalized name
            canonical = k_norm.replace(" ", "_")
        normalized[canonical] = v

    out = {}
    # activity type
    out["activity_type"] = normalized.get("activity_type")
    # date (use dateutil parser)
    raw_date = normalized.get("date")
    if raw_date is not None and not pd.isna(raw_date):
        try:
            out["date"] = dt_parser.parse(str(raw_date))
        except Exception:
            out["date"] = None
    else:
        out["date"] = None

    out["title"] = normalized.get("title")
    # distance: we attempt to parse. If there is an obvious miles marker, convert to km.
    dist_raw = normalized.get("distance")
    dist_val = parse_numeric(dist_raw)
    if dist_val is None and isinstance(dist_raw, str):
        # detect "mi" or "km"
        m = re.search(r"(\d+(\.\d+)?)\s*(km|mi)", dist_raw.lower())
        if m:
            val = float(m.group(1))
            unit = m.group(3)
            dist_val = val if unit == "km" else val * 1.609344

    if out["activity_type"] == "Pool Swim" or "Open Water Swimming":
        dist_val = dist_val / 1000

    out["distance_km"] = dist_val

    out["calories"] = parse_numeric(normalized.get("calories"))

    # time duration
    out["time_duration"] = parse_duration_to_timedelta(normalized.get("time"))

    out["avg_hr"] = parse_numeric(normalized.get("avg_hr"))
    out["max_hr"] = parse_numeric(normalized.get("max_hr"))

    # If CSV had a single combined column, try to split values heuristically

    avg_pace_raw = normalized.get("avg_pace")
    best_pace_raw = normalized.get("best_pace")
    if avg_pace_raw is None and normalized.get("avg_best_pace_combined"):
        # try to split by whitespace or '/'
        comb = str(normalized.get("avg_best_pace_combined"))
        pieces = comb.split()
        if len(pieces) >= 1:
            avg_pace_raw = pieces[0]
        if len(pieces) >= 2:
            best_pace_raw = pieces[1]

    out["avg_pace_sec_per_km"] = pace_to_seconds_per_km(avg_pace_raw, out["distance_km"])
    out["best_pace_sec_per_km"] = pace_to_seconds_per_km(best_pace_raw, out["distance_km"])

    out["total_ascent_m"] = parse_numeric(normalized.get("total_ascent"))
    out["total_descent_m"] = parse_numeric(normalized.get("total_descent"))
    out["moving_time"] = parse_duration_to_timedelta(normalized.get("moving_time"))
    out["elapsed_time"] = parse_duration_to_timedelta(normalized.get("elapsed_time"))

    # Save raw row for traceability as JSON
    out["raw_data"] = json.dumps({k: (None if pd.isna(v) else v) for k, v in row.items()}, default=str)
    return out

def read_csv_and_parse(path: Path):
    """
    Read CSV using pandas (robust) and yield parsed dicts.
    - This function normalizes header names and loops rows.
    """
    # Let pandas try to infer separator; many CSVs from exporters are comma or tab.
    # If the file is a .tsv, pandas will still read it if sep=None and engine='python'.
    df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8", ) 
    for _, row in df.iterrows():
        yield parse_row_to_dict(row.to_dict())