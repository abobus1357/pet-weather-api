from fastapi import FastAPI, HTTPException, Query

from .weather import WeatherError, fetch_weather

app = FastAPI(title="Weather API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/weather")
async def weather(
    lat: float = Query(..., ge=-90, le=90, description="Широта"),
    lon: float = Query(..., ge=-180, le=180, description="Долгота"),
):
    try:
        return await fetch_weather(lat, lon)
    except WeatherError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error
