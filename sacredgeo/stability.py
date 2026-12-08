"""Measured-site bearing stability: never turn ill-conditioned azimuth into H3 evidence.

The legacy initial_bearing_deg primitive returns a nominal mathematical angle.
This wrapper requires SiteRecord positional uncertainty and returns no angle
when a positional uncertainty disk overlaps a bearing singularity.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .site import SiteRecord, great_circle_km, initial_bearing_deg

@dataclass(frozen=True)
class BearingAssessment:
    status: str
    bearing_deg: Optional[float]
    reason: str

def _antipodal_lon(lon):
    return ((lon + 180.0 + 180.0) % 360.0) - 180.0

def assess_site_bearing(origin: SiteRecord, destination: SiteRecord) -> BearingAssessment:
    """Assess robustness against declared radial coordinate error bounds.

    Distances are calculated to the origin and its antipode *separately*,
    avoiding cancellation of near-180-degree central angles. A declared
    uncertainty of zero is an idealization, not a precision certificate.
    """
    origin.validate()
    destination.validate()
    a = (origin.latitude_deg, origin.longitude_deg)
    b = (destination.latitude_deg, destination.longitude_deg)
    try:
        nominal = initial_bearing_deg(*a, *b)
    except ValueError as exc:
        if "bearing is undefined" not in str(exc):
            raise
        return BearingAssessment("UNDEFINED", None, str(exc))
    combined_m = origin.coordinate_uncertainty_m + destination.coordinate_uncertainty_m
    close_m = 1000.0 * great_circle_km(*a, *b)
    if close_m <= combined_m:
        return BearingAssessment("UNSTABLE", None, "origin/destination uncertainty disks overlap the coincident-point singularity")
    anti_m = 1000.0 * great_circle_km(
        -origin.latitude_deg, _antipodal_lon(origin.longitude_deg), *b)
    if anti_m <= combined_m:
        return BearingAssessment("UNSTABLE", None, "positional uncertainty reaches the antipodal singularity")
    pole_m = 1000.0 * min(
        great_circle_km(*a, 90.0, 0.0),
        great_circle_km(*a, -90.0, 0.0))
    if pole_m <= origin.coordinate_uncertainty_m:
        return BearingAssessment("UNSTABLE", None, "origin uncertainty reaches a pole without a defined local north")
    return BearingAssessment(
        "RESOLVED_UNDER_DECLARED_UNCERTAINTY", nominal,
        "nominal bearing separated from singularities by the declared radial error bounds; not a statistical confidence statement")
