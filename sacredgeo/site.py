"""Empirical geospatial primitives for the Sacred Geo research track.

This module is intentionally separate from ``smc``. The Sacred Mathematics Core
uses exact arithmetic for mathematical objects. Sacred Geo works with measured
Earth coordinates, so floating-point arithmetic is permitted here and all
measurement uncertainty must remain explicit in the data record.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import atan2, cos, degrees, isfinite, radians, sin, sqrt
from typing import Optional

EARTH_MEAN_RADIUS_KM = 6371.0088

EVIDENCE_GRADES = {"A", "B", "C", "D", "UNVERIFIED"}

def _finite_number(value, name):
    try:
        ok = not isinstance(value, bool) and isinstance(value, (int, float)) and isfinite(value)
    except OverflowError:  # int too large for a float
        ok = False
    if not ok:
        raise ValueError(f"{name} must be a finite real number")


def _nonempty_text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


def _optional_year(value, name):
    # The JSON site-record schema allows only an integer or null.
    if value is not None and type(value) is not int:
        raise ValueError(f"{name} must be an integer or None")


def _coordinates(lat, lon):
    _finite_number(lat, "latitude")
    _finite_number(lon, "longitude")
    if not -90 <= lat <= 90:
        raise ValueError("latitude must be in [-90, 90]")
    if not -180 <= lon <= 180:
        raise ValueError("longitude must be in [-180, 180]")
    # Canonicalize exact geographic aliases without rounding nearby points.
    return lat, 0.0 if abs(lat) == 90 else (-180.0 if lon == 180 else lon)


def _longitude_delta(lon1, lon2):
    delta = lon2 - lon1
    if delta > 180:
        delta -= 360
    elif delta < -180:
        delta += 360
    return delta


@dataclass(frozen=True)
class SiteRecord:
    """Minimal typed record for a documented sacred/archaeological site."""

    site_id: str
    name: str
    latitude_deg: float
    longitude_deg: float
    coordinate_uncertainty_m: float
    site_type: str
    source_uri: str
    evidence_grade: str = "UNVERIFIED"
    culture: Optional[str] = None
    tradition: Optional[str] = None
    date_start_year: Optional[int] = None
    date_end_year: Optional[int] = None

    def validate(self) -> None:
        _nonempty_text(self.site_id, "site_id")
        _nonempty_text(self.name, "name")
        _coordinates(self.latitude_deg, self.longitude_deg)
        _finite_number(self.coordinate_uncertainty_m, "coordinate_uncertainty_m")
        if self.coordinate_uncertainty_m < 0:
            raise ValueError("coordinate_uncertainty_m must be >= 0")
        _nonempty_text(self.site_type, "site_type")
        _nonempty_text(self.source_uri, "source_uri")
        if not isinstance(self.evidence_grade, str) or self.evidence_grade not in EVIDENCE_GRADES:
            raise ValueError(f"unsupported evidence_grade: {self.evidence_grade}")
        _optional_year(self.date_start_year, "date_start_year")
        _optional_year(self.date_end_year, "date_end_year")
        if (
            self.date_start_year is not None
            and self.date_end_year is not None
            and self.date_start_year > self.date_end_year
        ):
            raise ValueError("date_start_year must be <= date_end_year")


def great_circle_km(
    lat1_deg: float,
    lon1_deg: float,
    lat2_deg: float,
    lon2_deg: float,
    *,
    radius_km: float = EARTH_MEAN_RADIUS_KM,
) -> float:
    """Haversine great-circle distance on a spherical Earth model."""
    _finite_number(radius_km, "radius_km")
    if radius_km <= 0:
        raise ValueError("radius_km must be > 0")
    lat1_deg, lon1_deg = _coordinates(lat1_deg, lon1_deg)
    lat2_deg, lon2_deg = _coordinates(lat2_deg, lon2_deg)
    lat1, lat2 = map(radians, (lat1_deg, lat2_deg))
    dlat = radians(lat2_deg - lat1_deg)
    dlon = radians(_longitude_delta(lon1_deg, lon2_deg))
    a = sin(dlat / 2.0) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2.0) ** 2
    # 1 - a, written as the same formula measured to the antipode.  Subtracting
    # from 1 would round away gaps of several centimetres near the antipode.
    b = sin(radians(lat1_deg + lat2_deg) / 2.0) ** 2 + cos(lat1) * cos(lat2) * cos(dlon / 2.0) ** 2
    return 2.0 * radius_km * atan2(sqrt(max(0.0, a)), sqrt(max(0.0, b)))


def initial_bearing_deg(
    lat1_deg: float, lon1_deg: float, lat2_deg: float, lon2_deg: float
) -> float:
    """Initial great-circle bearing clockwise from true north.

    Reject coincident and antipodal points, and a polar origin (no unique
    local true-north reference). No tolerance-based merging of nearby points.
    """
    lat1_deg, lon1_deg = _coordinates(lat1_deg, lon1_deg)
    lat2_deg, lon2_deg = _coordinates(lat2_deg, lon2_deg)
    delta = _longitude_delta(lon1_deg, lon2_deg)
    if lat1_deg == lat2_deg and delta == 0:
        raise ValueError("bearing is undefined for identical points")
    if lat1_deg == -lat2_deg and (abs(delta) == 180 or abs(lat1_deg) == 90):
        raise ValueError("bearing is undefined for antipodal points")
    if abs(lat1_deg) == 90:
        raise ValueError("bearing is undefined at a polar origin")
    if abs(lat2_deg) == 90:
        return 0.0 if lat2_deg > 0 else 180.0
    lat1, lat2 = map(radians, (lat1_deg, lat2_deg))
    dlon = radians(delta)
    y = sin(dlon) * cos(lat2)
    x = cos(lat1) * sin(lat2) - sin(lat1) * cos(lat2) * cos(dlon)
    return (degrees(atan2(y, x)) + 360.0) % 360.0


def angular_difference_deg(a_deg: float, b_deg: float) -> float:
    """Smallest unsigned separation between two azimuths, in [0, 180]."""
    _finite_number(a_deg, "azimuth")
    _finite_number(b_deg, "azimuth")
    difference = a_deg - b_deg
    _finite_number(difference, "azimuth difference")
    return abs((difference + 180.0) % 360.0 - 180.0)
