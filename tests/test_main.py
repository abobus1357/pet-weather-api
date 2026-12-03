import asyncio

from fastapi.testclient import TestClient

import app.main as main
from app import weather

client = TestClient(main.app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_weather(monkeypatch):
    async def fake_fetch(lat, lon):
        return {
            "latitude": lat,
            "longitude": lon,
            "temperature": 21.5,
            "wind_speed": 3.2,
            "weather_code": 0,
            "time": "2026-12-03T12:00",
            "cached": False,
        }

    monkeypatch.setattr(main, "fetch_weather", fake_fetch)

    response = client.get("/weather", params={"lat": 55.75, "lon": 37.61})

    assert response.status_code == 200
    assert response.json()["temperature"] == 21.5


def test_invalid_latitude():
    response = client.get("/weather", params={"lat": 100, "lon": 37.61})

    assert response.status_code == 422


def test_invalid_longitude():
    response = client.get("/weather", params={"lat": 55.75, "lon": 200})

    assert response.status_code == 422


def test_weather_service_error(monkeypatch):
    async def fake_fetch(lat, lon):
        raise weather.WeatherError("Сервис погоды недоступен")

    monkeypatch.setattr(main, "fetch_weather", fake_fetch)

    response = client.get("/weather", params={"lat": 55.75, "lon": 37.61})

    assert response.status_code == 502
    assert response.json()["detail"] == "Сервис погоды недоступен"


def test_cache_returns_saved_value(monkeypatch):
    calls = 0

    async def fake_load(lat, lon):
        nonlocal calls
        calls += 1
        return {
            "latitude": lat,
            "longitude": lon,
            "temperature": 10.0,
            "wind_speed": 1.0,
            "weather_code": 1,
            "time": "2026-12-03T12:00",
        }

    weather.clear_cache()
    monkeypatch.setattr(weather, "_load_weather", fake_load)

    first = asyncio.run(weather.fetch_weather(10.0, 20.0))
    second = asyncio.run(weather.fetch_weather(10.0, 20.0))

    assert calls == 1
    assert first["cached"] is False
    assert second["cached"] is True
