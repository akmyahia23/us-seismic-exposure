"""Earthquake counts by U.S. state from the USGS ComCat catalog.

Data source: USGS FDSN event web service, https://earthquake.usgs.gov/fdsnws/event/1/

Events are requested inside three latitude-longitude boxes (conterminous U.S., Alaska east of
the 180th meridian, Hawaii). A box also covers parts of Canada, Mexico and the ocean, so each
event is assigned to a state from the catalog's own "place" description. Events whose place
text names no U.S. state are reported separately as unassigned and are not counted for any state.
"""
from __future__ import annotations

import io
import re

import pandas as pd
import requests

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
REGIONS = {
    "conterminous": dict(minlatitude=24.5, maxlatitude=49.5, minlongitude=-125.0, maxlongitude=-66.5),
    "alaska": dict(minlatitude=51.0, maxlatitude=72.0, minlongitude=-180.0, maxlongitude=-129.0),
    "hawaii": dict(minlatitude=18.5, maxlatitude=23.0, minlongitude=-161.0, maxlongitude=-154.0),
}

STATES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
    "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
    "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY", "North Carolina": "NC",
    "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX",
    "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
    "Wisconsin": "WI", "Wyoming": "WY",
}
ABBR = {v: k for k, v in STATES.items()}
_NAMES = sorted(STATES, key=len, reverse=True)       # "West Virginia" before "Virginia"
_NON_US = re.compile(r"\b(Baja California|Gulf of California|Sonora|Chihuahua|Coahuila|British Columbia|Yukon|"
                     r"Vancouver Island|Queen Charlotte|Haida Gwaii|Quebec|Ontario|New Brunswick|Canada|Russia|Cuba|Bahamas)\b", re.I)


def state_from_place(place) -> str | None:
    """Return the two-letter state code named in a USGS place string, or None."""
    if not isinstance(place, str) or not place.strip():
        return None
    p = place.strip()
    if _NON_US.search(p):
        return None
    if re.search(r",\s*Mexico\s*$", p, re.I) or re.fullmatch(r"(?i).*\bMexico\b.*", p) and "New Mexico" not in p:
        return None
    tail = p.rsplit(",", 1)[-1].strip()
    if tail.upper() in ABBR and len(tail) == 2:
        return tail.upper()
    for name in _NAMES:
        if re.search(rf"\b{name}\b", p, re.I):
            return STATES[name]
    return None


def fetch_region(region: str, start: str, end: str, min_magnitude: float, session=None, timeout: int = 120) -> pd.DataFrame:
    params = dict(format="csv", starttime=start, endtime=end, minmagnitude=min_magnitude, eventtype="earthquake",
                  orderby="time-asc", **REGIONS[region])
    r = (session or requests).get(URL, params=params, timeout=timeout)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
    df["query_region"] = region
    return df


def assign(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="id").copy()
    df["state"] = df["place"].map(state_from_place)
    df["year"] = pd.to_datetime(df["time"], utc=True, format="ISO8601").dt.year
    return df


def by_state(df: pd.DataFrame) -> pd.DataFrame:
    a = df.dropna(subset=["state"])
    g = a.groupby("state").agg(events=("id", "count"), largest_magnitude=("mag", "max"),
                               first_year=("year", "min"), last_year=("year", "max")).sort_values("events", ascending=False)
    g.insert(0, "state_name", [ABBR[s] for s in g.index])
    return g.reset_index()
