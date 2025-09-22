from datetime import timedelta
from typing import Dict, Any, Optional
import pandas as pd
import re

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
    if s == '0':
        return 0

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