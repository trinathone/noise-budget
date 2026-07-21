from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import math

app = FastAPI()

HEADPHONE_PRESETS = [
    {"name": "Sony WH-1000XM5", "anc_db": 30, "max_volume_db": 103},
    {"name": "Sony WH-1000XM4", "anc_db": 28, "max_volume_db": 103},
    {"name": "Apple AirPods Pro 2", "anc_db": 29, "max_volume_db": 102},
    {"name": "Apple AirPods Max", "anc_db": 31, "max_volume_db": 105},
    {"name": "Bose QC45", "anc_db": 27, "max_volume_db": 103},
    {"name": "Bose QC Ultra", "anc_db": 30, "max_volume_db": 103},
    {"name": "Samsung Galaxy Buds Pro", "anc_db": 26, "max_volume_db": 101},
    {"name": "Jabra Evolve2 85", "anc_db": 26, "max_volume_db": 104},
    {"name": "Generic/Unknown", "anc_db": 0, "max_volume_db": 103},
    {"name": "No ANC Headphones", "anc_db": 0, "max_volume_db": 110},
    {"name": "Earbuds (no ANC)", "anc_db": 0, "max_volume_db": 105},
]


class CalculateRequest(BaseModel):
    anc_db: float
    room_db: float
    volume_pct: float
    headphone_model: str = "Generic/Unknown"
    hours_per_day: float = 8


class HeadphonesRequest(BaseModel):
    search: str


@app.get("/health")
async def health():
    return {"status": "ok", "service": "noise-budget"}


@app.get("/api/presets")
async def get_presets():
    return HEADPHONE_PRESETS


@app.post("/api/headphones")
async def search_headphones(request: HeadphonesRequest):
    search_term = request.search.lower()
    matches = [h for h in HEADPHONE_PRESETS if search_term in h["name"].lower()]
    return {"matches": matches}


@app.post("/api/calculate")
async def calculate(request: CalculateRequest):
    max_volume_db = 103
    for preset in HEADPHONE_PRESETS:
        if preset["name"].lower() == request.headphone_model.lower():
            max_volume_db = preset["max_volume_db"]
            break

    listening_db = max_volume_db * (request.volume_pct / 100)
    effective_db = listening_db

    osha_limit_db = 90
    who_limit_db = 85
    niosh_limit_db = 85

    if effective_db <= niosh_limit_db:
        safe_hours_per_day = 16.0
    else:
        exponent = (effective_db - niosh_limit_db) / 3.0
        safe_hours_per_day = 8.0 / (2.0 ** exponent)

    daily_dose_pct = (request.hours_per_day / safe_hours_per_day) * 100 if safe_hours_per_day > 0 else 100

    if daily_dose_pct < 100:
        verdict = "SAFE"
    elif daily_dose_pct < 150:
        verdict = "BORDERLINE"
    else:
        verdict = "UNSAFE"

    if effective_db <= niosh_limit_db:
        verdict_reason = f"At {effective_db:.1f} dB you get unlimited safe exposure. You planned {request.hours_per_day} hrs."
    else:
        verdict_reason = f"At {effective_db:.1f} dB you get {safe_hours_per_day:.1f} hrs/day safe. You planned {request.hours_per_day} hrs."

    safe_volume = (niosh_limit_db / max_volume_db) * 100

    recommendations = []
    if verdict != "SAFE":
        volume_needed = (niosh_limit_db / max_volume_db) * 100
        recommendations.append(f"Lower volume to {volume_needed:.0f}% to stay safe for 8 hrs")
        recommendations.append("Take a 15-min break every 90 mins")
    recommendations.append(f"At current settings: safe for max {safe_hours_per_day:.1f} hrs today")

    hours = int(safe_hours_per_day)
    minutes = int((safe_hours_per_day - hours) * 60)
    safe_hours_display = f"{hours}h {minutes}m" if hours > 0 else f"{minutes}m"

    return {
        "effective_db": round(effective_db, 1),
        "safe_hours_per_day": round(safe_hours_per_day, 1),
        "safe_hours_display": safe_hours_display,
        "verdict": verdict,
        "verdict_reason": verdict_reason,
        "osha_limit_db": osha_limit_db,
        "who_limit_db": who_limit_db,
        "niosh_limit_db": niosh_limit_db,
        "daily_dose_pct": round(daily_dose_pct),
        "recommendations": recommendations,
        "volume_to_be_safe": round(safe_volume, 1),
    }


app.mount("/", StaticFiles(directory="static", html=True), name="static")
