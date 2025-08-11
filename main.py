"""
FastAPI application exposing endpoints for the Vadika astrology backend.

The `/predict` endpoint accepts a JSON payload containing a person's
birth date, birth time and birth place.  It returns the computed
astrological chart, planetary data, dashas, Sade Sati status, detected
doshas and a text interpretation.  All calculations are performed by
functions in `astro_utils.py`.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from astro_utils import (
    ChartData,
    build_chart,
    generate_interpretation,
    parse_birth_details,
)


class PredictionRequest(BaseModel):
    birthDate: str = Field(..., example="1990-12-15", description="Date of birth (YYYY-MM-DD)")
    birthTime: str = Field(..., example="05:30+05:30", description="Time of birth (HH:MM with optional timezone, e.g. '+05:30')")
    birthPlace: str = Field(..., example="Pune, Maharashtra, India", description="Place of birth")


class PredictionResponse(BaseModel):
    planets: list
    houses: list
    dashas: list
    sadeSatiActive: bool
    doshas: list
    interpretation: str


app = FastAPI(title="Vadika Astrology API", version="0.1")


@app.post("/predict", response_model=PredictionResponse)
async def predict(req: PredictionRequest):
    """Compute astrological data and generate a prediction."""
    try:
        birth_dt, lat, lon = parse_birth_details(req.birthDate, req.birthTime, req.birthPlace)
        chart_data: ChartData = build_chart(birth_dt, lat, lon)
        interpretation = generate_interpretation(chart_data)
        return PredictionResponse(
            planets=chart_data.planets,
            houses=chart_data.houses,
            dashas=chart_data.dashas,
            sadeSatiActive=chart_data.sade_sati_active,
            doshas=chart_data.doshas,
            interpretation=interpretation,
        )
    except ImportError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")