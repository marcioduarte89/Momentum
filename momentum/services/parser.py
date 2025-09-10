"""
CSV parsing utilities.

Key points & non-trivial parts are documented inline:
- normalizes column names so the CSV can have slightly different headers
- robust parsing of dates (dateutil)
- robust parsing of durations (H:M:S or M:S)
- pace parsing (e.g., "4:35" as min:sec per km)
- distance normalization (assumes the CSV distance is in KM; if in miles detect by heuristics)
"""

from typing import Dict, Any, Optional
import pandas as pd
from dateutil import parser as dt_parser
import re
from datetime import timedelta
import json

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

def parse_duration_to_timedelta(s: Optional[str]) -> Optional[timedelta]:
    """Parse duration strings like '1:23:45', '45:30' (MM:SS) or '0:12:34' -> timedelta."""
    if s is None or (isinstance(s, float) and pd.isna(s)):
        return None
    s = str(s).strip()
    if s == "":
        return None
    
    # sometimes pandas reads durations as floats (seconds). Try float fallback
    try:
        f = float(s)
        # if it's obviously seconds (e.g., 3600)
        if f > 0:
            return timedelta(seconds=int(f))
    except Exception:
        pass

    parts = s.split(":")
    try:
        parts = [int(p) for p in parts]
    except ValueError:
        # Sometimes there are weird characters; strip non-digits
        cleaned = re.findall(r"\d+", s)
        if not cleaned:
            return None
        parts = [int(x) for x in cleaned] 

    if len(parts) == 1:
        return timedelta(seconds=parts[0])
    if len(parts) == 2:
        minutes, seconds = parts
        return timedelta(seconds=seconds, minutes=minutes)
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return timedelta(hours=hours, minutes=minutes, seconds=seconds)
    # fallback
    return None

def pace_to_seconds_per_km(s: Optional[str], distance_km: Optional[float] = None) -> Optional[int]:
    """
    Convert pace strings into seconds per km.
    Pace may be like '4:30' = 4min 30sec / km, or '7:15 /km' etc.
    If pace is instead speed (km/h) this function does not detect that.
    """
    if s is None or (isinstance(s, float) and pd.isna(s)):
        return None
    s = str(s).lower().strip()
    if s == "":
        return None

    # extract H:M:S or M:S numbers
    m = re.search(r"(\d+:\d+(?::\d+)?)", s)
    if m:
        td = parse_duration_to_timedelta(m.group(1))
        if td is None:
            return None
        # convert to seconds per km directly
        return int(td.total_seconds())

    # if it contains "min/km" or "/km" and numbers separated by space maybe: try to catch number before "/km"
    m2 = re.search(r"(\d+(\.\d+)?)\s*/\s*km", s)
    if m2:
        # value may be minutes (e.g., "4.5 /km" meaning 4.5 minutes)
        val = float(m2.group(1))
        seconds = int(val * 60)
        return seconds

    # sometimes pace column may contain speed like "12.5 km/h" -> convert to pace
    m3 = re.search(r"(\d+(\.\d+)?)\s*km\/h", s)
    if m3:
        kmh = float(m3.group(1))
        if kmh == 0:
            return None
        seconds_per_km = int(3600.0 / kmh)
        return seconds_per_km

    # fallback: if the cell is a float and we also have distance and time, compute pace externally
    return None

def parse_numeric(s: Optional[Any]) -> Optional[float]:
    """Try to convert a string to float, stripping commas etc."""
    if s is None or (isinstance(s, float) and pd.isna(s)):
        return None
    try:
        s_str = str(s).strip().replace(",", "")
        return float(s_str)
    except Exception:
        return None
    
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

    if out["activity_type"] is "Pool Swim" or "Open Water Swimming":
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

def read_csv_and_parse(path: str):
    """
    Read CSV using pandas (robust) and yield parsed dicts.
    - This function normalizes header names and loops rows.
    """
    # Let pandas try to infer separator; many CSVs from exporters are comma or tab.
    # If the file is a .tsv, pandas will still read it if sep=None and engine='python'.
    df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8") 
    for _, row in df.iterrows():
        yield parse_row_to_dict(row.to_dict())