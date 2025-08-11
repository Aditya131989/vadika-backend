"""
Utility functions for Vedic astrology calculations.

This module wraps calls to the open‑source VedicAstro library to generate
charts and planetary periods.  Where third‑party functionality is not
available in this environment (e.g. VedicAstro cannot be installed here),
the functions include descriptive comments so that a developer can fill
in the logic on a properly configured system.

References
----------
* A Janma Kundali or Vedic birth chart maps the positions of planets within
  zodiac signs and houses at the precise time and location of a person's
  birth【602452818068461†L22-L24】.  The chart requires accurate inputs for
  date, time and place of birth【602452818068461†L35-L37】.
* The Vimshottari dasha system divides a human life into nine major
  planetary periods totaling 120 years【729552798528350†L162-L173】.  Each
  period (mahadasha) is ruled by a planet; the sequence and remaining
  duration depend on the Moon's position in the natal chart【729552798528350†L200-L211】.
* Sade Sati refers to the seven‑and‑a‑half‑year transit of Saturn
  relative to the natal Moon【660184282887133†L128-L147】.  It begins when
  Saturn enters the sign before the natal Moon and lasts until Saturn
  leaves the sign after it.  Astrologers associate this period with
  challenges and karmic lessons.
* Doshas are imbalances or afflictions in a birth chart arising from
  unfavourable planetary placements (e.g. Mangal Dosha, Shani Dosha and
  Kaal Sarp Dosha)【413671381696050†L118-L124】.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from dateutil import parser
from geopy.geocoders import Nominatim

try:
    # Import VedicAstro only if installed.  On systems where the package is
    # unavailable, these imports will fail, and stub implementations will
    # provide meaningful error messages.
    from vedicastro import VedicHoroscopeData
except ImportError:
    VedicHoroscopeData = None  # type: ignore


@dataclass
class ChartData:
    """A container for computed astrological information."""

    chart: Dict
    planets: List[Dict]
    houses: List[Dict]
    dashas: List[Dict]
    sade_sati_active: bool
    doshas: List[str]


def get_location_coordinates(place_name: str) -> Tuple[float, float]:
    """Resolve a place name to geographic coordinates using geopy.

    Parameters
    ----------
    place_name: str
        A human‑readable location (e.g. "Pune, Maharashtra, India").

    Returns
    -------
    Tuple[float, float]
        Latitude and longitude of the location.

    Raises
    ------
    ValueError
        If the location cannot be geocoded.
    """
    geolocator = Nominatim(user_agent="vadika_app")
    location = geolocator.geocode(place_name)
    if location is None:
        raise ValueError(f"Could not resolve location: {place_name}")
    return float(location.latitude), float(location.longitude)


def build_chart(
    birth_datetime: datetime, latitude: float, longitude: float
) -> ChartData:
    """Compute a Vedic birth chart and related data.

    This function uses the VedicAstro library to generate a chart, compute
    planetary and house data, and derive Vimshottari dashas.  If
    VedicAstro is not installed, an informative exception is raised.

    Parameters
    ----------
    birth_datetime: datetime
        The exact local date and time of birth (timezone‑aware).
    latitude: float
        Geographic latitude of the birth place.
    longitude: float
        Geographic longitude of the birth place.

    Returns
    -------
    ChartData
        A data structure containing raw chart information, planetary
        positions, houses, dashas and placeholders for Sade Sati and
        dosha analysis.
    """
    if VedicHoroscopeData is None:
        raise ImportError(
            "vedicastro package is not available in this environment. "
            "Install vedicastro (and its dependency flatlib) to enable chart generation."
        )

    # Generate the horoscope using VedicAstro.  The library expects a
    # timezone‑aware datetime in UTC.  Convert the provided datetime to
    # UTC using astimezone().  Note: clients must ensure birth_datetime
    # includes the correct timezone.
    dt_utc = birth_datetime.astimezone(tz=None)
    astro = VedicHoroscopeData()
    chart = astro.generate_chart(dt_utc, latitude, longitude)
    planets = astro.get_planets_data_from_chart(chart)
    houses = astro.get_houses_data_from_chart(chart)
    dashas = astro.compute_vimshottari_dasa(chart)

    # Determine if the individual is currently experiencing Sade Sati.
    # A full implementation would calculate the current position of Saturn
    # relative to the natal Moon, as described in the Wikipedia article
    #【660184282887133†L128-L147】.  For the proof of concept we return False.
    sade_sati_active = False

    # Identify doshas.  Implementations may check for Mangal Dosha,
    # Shani Dosha, Kaal Sarp Dosha, etc., by examining planetary
    # positions.  The Times of India article explains that doshas are
    # flaws in the birth chart caused by unfavourable planetary
    # alignments【413671381696050†L118-L124】.  For now, return an empty list.
    doshas: List[str] = []

    return ChartData(
        chart=chart,
        planets=planets,
        houses=houses,
        dashas=dashas,
        sade_sati_active=sade_sati_active,
        doshas=doshas,
    )


def parse_birth_details(
    birth_date: str, birth_time: str, birth_place: str
) -> Tuple[datetime, float, float]:
    """Parse user‑provided birth details into usable objects.

    The date and time strings are combined and parsed into a timezone‑aware
    datetime.  The place name is geocoded into latitude and longitude.

    Parameters
    ----------
    birth_date: str
        Date of birth in ISO format (YYYY‑MM‑DD).
    birth_time: str
        Time of birth in 24‑hour format (HH:MM) with optional timezone
        suffix (e.g. `05:30+05:30`).
    birth_place: str
        A descriptive place name (city, region, country).

    Returns
    -------
    Tuple[datetime, float, float]
        The parsed datetime and geographic coordinates.
    """
    # Combine the date and time into a single string.  If the time includes a
    # timezone offset (e.g. "+05:30"), dateutil will honour it.
    dt = parser.isoparse(f"{birth_date}T{birth_time}")
    lat, lon = get_location_coordinates(birth_place)
    return dt, lat, lon


def generate_interpretation(chart_data: ChartData) -> str:
    """Generate a human‑readable interpretation of astrological data.

    This placeholder uses a simple rule‑based summary.  In a production
    application you might call a large language model (LLM) such as
    OpenAI's GPT‑4 with a carefully crafted prompt to produce
    personalised predictions.  The prompt should describe the
    individual's planetary positions, dashas, Sade Sati status and
    doshas, then ask the model to infer themes about their past,
    present and future.

    Parameters
    ----------
    chart_data: ChartData
        The raw astrological data to interpret.

    Returns
    -------
    str
        A textual prediction.
    """
    # Example of simple interpretation logic.  In real use, replace this
    # with a call to an AI model.
    current_major_dasha = chart_data.dashas[0]["mahadasha_lord"] if chart_data.dashas else "unknown"
    prediction = (
        f"You are currently under the influence of {current_major_dasha} mahadasha. "
        f"This period emphasises the qualities of {current_major_dasha}. "
        f"Based on your planetary positions and houses, you may experience growth "
        f"in areas ruled by this planet. "
    )
    if chart_data.sade_sati_active:
        prediction += (
            "You are also going through Sade Sati, a challenging period when Saturn "
            "transits around your natal Moon【660184282887133†L128-L147】. "
            "Focus on patience and perseverance during this time. "
        )
    if chart_data.doshas:
        prediction += (
            "Your chart contains the following doshas (imbalances)【413671381696050†L118-L124】: "
            + ", ".join(chart_data.doshas)
            + ". Consider consulting a qualified astrologer for remedies. "
        )
    return prediction