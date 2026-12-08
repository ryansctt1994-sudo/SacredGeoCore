"""Sacred Geo empirical research primitives.

Separate evidence domain from the exact-arithmetic Sacred Mathematics Core.
"""

from .stability import BearingAssessment, assess_site_bearing

from .site import (
    EARTH_MEAN_RADIUS_KM,
    SiteRecord,
    angular_difference_deg,
    great_circle_km,
    initial_bearing_deg,
)

__all__ = [
    "EARTH_MEAN_RADIUS_KM",
    "BearingAssessment",
    "assess_site_bearing",
    "SiteRecord",
    "angular_difference_deg",
    "great_circle_km",
    "initial_bearing_deg",
]
