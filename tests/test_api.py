import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import main
from database import Base, get_db
from exceptions import WeatherTimeoutError


@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Создаёт отдельную временную базу и тестовый HTTP-клиент
    для каждого теста.
    """

    database_file = tmp_path / "test_weather.db"

    test_engine = create_engine(
        f"sqlite:///{database_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    # Подменяем обычную зависимость FastAPI.
    main.app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setitem(main.app.state._state, "db_engine", test_engine)

    try:
        with TestClient(main.app) as test_client:
            yield test_client
    finally:
        main.app.dependency_overrides.pop(get_db, None)
        test_engine.dispose()


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Weather API"
    }


def test_create_and_read_city(client):
    create_response = client.post(
        "/cities",
        json={
            "name": "Moscow",
            "country": "Russia",
            "latitude": 55.75, "longitude": 37.62,
        },
    )

    assert create_response.status_code == 201

    created_city = create_response.json()

    assert created_city["name"] == "Moscow"
    assert created_city["country"] == "Russia"
    assert isinstance(created_city["id"], int)

    city_id = created_city["id"]

    get_response = client.get(f"/cities/{city_id}")

    assert get_response.status_code == 200
    assert get_response.json() == created_city

    list_response = client.get("/cities")

    assert list_response.status_code == 200
    assert list_response.json() == [created_city]


def test_update_and_delete_city(client):
    create_response = client.post(
        "/cities",
        json={
            "name": "Moscow",
            "country": "Russia",
            "latitude": 55.75, "longitude": 37.62,
        },
    )

    assert create_response.status_code == 201
    city_id = create_response.json()["id"]

    put_response = client.put(
        f"/cities/{city_id}",
        json={
            "name": "London",
            "country": "United Kingdom",
            "latitude": 51.5, "longitude": -0.1,
        },
    )

    assert put_response.status_code == 200
    assert put_response.json()["name"] == "London"
    assert put_response.json()["country"] == "United Kingdom"

    patch_response = client.patch(
        f"/cities/{city_id}",
        json={"name": "Manchester", "latitude": 53.48, "longitude": -2.24},
    )

    assert patch_response.status_code == 200
    assert patch_response.json()["name"] == "Manchester"
    assert patch_response.json()["country"] == "United Kingdom"

    delete_response = client.delete(f"/cities/{city_id}")

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = client.get(f"/cities/{city_id}")

    assert get_response.status_code == 404
    assert get_response.json()["error"] == "CITY_NOT_FOUND"


def test_invalid_city_data(client):
    response = client.post(
        "/cities",
        json={
            "name": "M",
            "country": "Russia",
            "latitude": 55.75, "longitude": 37.62,
        },
    )

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"


def test_invalid_temperature_unit(client):
    response = client.get(
        "/weather/current",
        params={
            "city": "Moscow",
            "unit": "kelvin",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"] == "VALIDATION_ERROR"


def test_weather_for_saved_city(client, monkeypatch):
    create_response = client.post(
        "/cities",
        json={
            "name": "Moscow",
            "country": "Russia",
            "latitude": 55.75, "longitude": 37.62,
        },
    )

    assert create_response.status_code == 201
    city_id = create_response.json()["id"]

    async def fake_get_weather(location, unit):
        city, country = location["name"], location["country"]
        assert city == "Moscow"
        assert country == "Russia"
        assert location["latitude"] == 55.75

        return {
            "city": city,
            "country": country,
            "latitude": 55.75,
            "longitude": 37.62,
            "temperature": 20.0,
            "unit": unit,
            "humidity": 60,
            "wind_speed": 10.0,
            "wind_speed_unit": "km/h",
        }

    # Подменяем функцию там, где её использует main.py.
    monkeypatch.setattr(main, "weather_at_location", fake_get_weather)

    response = client.get(f"/cities/{city_id}/weather")

    assert response.status_code == 200
    assert response.json()["city"] == "Moscow"
    assert response.json()["temperature"] == 20.0


def test_weather_service_timeout(client, monkeypatch):
    async def fake_get_weather(city, unit, country=None):
        raise WeatherTimeoutError()

    monkeypatch.setattr(main, "get_weather", fake_get_weather)

    response = client.get(
        "/weather/current",
        params={"city": "Moscow"},
    )

    assert response.status_code == 504
    assert response.json()["error"] == "WEATHER_TIMEOUT"

def test_city_whitespace_is_trimmed_and_blank_rejected(client):
    response = client.post("/cities", json={"name": "  London  ", "country": " GB ", "latitude": 51.5, "longitude": -0.1})
    assert response.status_code == 201
    assert response.json()["name"] == "London"
    assert response.json()["country"] == "GB"
    assert client.post("/cities", json={"name": "  ", "country": "GB"}).status_code == 422
    assert client.get("/weather/current", params={"city": "  "}).status_code == 422


def test_patch_rejects_null_and_requires_paired_coordinates(client):
    created = client.post("/cities", json={"name": "London", "country": "GB", "latitude": 51.5, "longitude": -0.1}).json()
    city_id = created["id"]
    for payload in ({"name": None}, {"latitude": None}, {"latitude": 50}, {"name": "Paris"}):
        assert client.patch(f"/cities/{city_id}", json=payload).status_code == 422
    assert client.get(f"/cities/{city_id}").json() == created
    assert client.patch(f"/cities/{city_id}", json={"latitude": 52, "longitude": 0}).status_code == 200


def test_location_errors_are_distinct(client, monkeypatch):
    from exceptions import AmbiguousLocationError, LocationNotFoundError
    async def missing(*args, **kwargs):
        raise LocationNotFoundError()
    monkeypatch.setattr(main, "get_weather", missing)
    assert client.get("/cities/999").json()["error"] == "CITY_NOT_FOUND"
    assert client.get("/weather/current?city=London").json()["error"] == "LOCATION_NOT_FOUND"
    async def ambiguous(*args, **kwargs):
        raise AmbiguousLocationError([{"name": "London", "latitude": 1, "longitude": 2}])
    monkeypatch.setattr(main, "get_weather", ambiguous)
    response = client.get("/weather/current?city=London")
    assert response.status_code == 409
    assert response.json()["locations"][0]["latitude"] == 1


def test_legacy_city_requires_coordinates_then_uses_them(client, monkeypatch):
    from sqlalchemy import text
    with main.app.state.db_engine.begin() as conn:
        conn.execute(text("INSERT INTO cities (name, country) VALUES ('London', 'GB')"))
    city = client.get('/cities').json()[0]
    response = client.get(f"/cities/{city['id']}/weather")
    assert response.status_code == 409
    assert response.json()['error'] == 'COORDINATES_REQUIRED'
    assert client.patch(f"/cities/{city['id']}", json={'latitude': 51.5, 'longitude': -0.1}).status_code == 200
    async def weather(location, unit):
        assert (location['latitude'], location['longitude']) == (51.5, -0.1)
        return {'city': location['name'], 'country': location['country'], 'latitude': 51.5, 'longitude': -0.1,
                'temperature': 10, 'unit': unit, 'humidity': 60, 'wind_speed': 2}
    monkeypatch.setattr(main, 'weather_at_location', weather)
    assert client.get(f"/cities/{city['id']}/weather").status_code == 200
