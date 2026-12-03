from datetime import datetime, timedelta, timezone

import httpx

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
CACHE_TTL = timedelta(minutes=10)

_cache = {}


class WeatherError(Exception):
    pass


def clear_cache():
    _cache.clear()


async def _load_weather(lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,wind_speed_10m,weather_code",
        "timezone": "auto",
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(OPEN_METEO_URL, params=params)
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPError as error:
        raise WeatherError("Сервис погоды недоступен") from error

    current = payload.get("current") or {}

    return {
        "latitude": payload.get("latitude", lat),
        "longitude": payload.get("longitude", lon),
        "temperature": current.get("temperature_2m"),
        "wind_speed": current.get("wind_speed_10m"),
        "weather_code": current.get("weather_code"),
        "time": current.get("time"),
    }


async def fetch_weather(lat, lon):
    key = (round(lat, 3), round(lon, 3))
    cached = _cache.get(key)

    if cached:
        age = datetime.now(timezone.utc) - cached["saved_at"]
        if age < CACHE_TTL:
            return {**cached["data"], "cached": True}

    data = await _load_weather(lat, lon)
    _cache[key] = {
        "saved_at": datetime.now(timezone.utc),
        "data": data,
    }

    return {**data, "cached": False}
