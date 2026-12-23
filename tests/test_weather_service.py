import httpx
import pytest
from fastapi.testclient import TestClient

import main
import weather_service
from exceptions import LocationNotFoundError, AmbiguousLocationError, WeatherServiceError, WeatherTimeoutError
from schemas import TemperatureUnit


@pytest.fixture
def mock_upstream(monkeypatch):
    real_client = httpx.AsyncClient
    responses = []
    requests = []

    def handler(request):
        requests.append(request)
        response = responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.setattr(weather_service.httpx, "AsyncClient", lambda **kwargs: real_client(transport=httpx.MockTransport(handler), **kwargs))
    return responses, requests


def test_selects_exact_city_and_country_code(mock_upstream):
    responses, requests = mock_upstream
    responses.extend([
        httpx.Response(200, json={"results": [
            {"name": "Londonville", "country": "United States", "country_code": "US", "latitude": 1, "longitude": 2},
            {"name": "London", "country": "United Kingdom", "country_code": "GB", "latitude": 51.5, "longitude": -0.1},
        ]}),
        httpx.Response(200, json={"current": {"temperature_2m": 20, "relative_humidity_2m": 50, "wind_speed_10m": 12}}),
    ])
    import asyncio
    result = asyncio.run(weather_service.get_weather(" London ", TemperatureUnit.FAHRENHEIT, " gb "))
    assert (result.city, result.country, result.temperature, result.unit) == ("London", "United Kingdom", 68, TemperatureUnit.FAHRENHEIT)
    assert requests[1].url.params["latitude"] == "51.5"


def test_alternate_name_is_accepted(mock_upstream):
    responses, _ = mock_upstream
    responses.extend([
        httpx.Response(200, json={"results": [{"name": "München", "country": "Germany", "latitude": 48.1, "longitude": 11.6}]}),
        httpx.Response(200, json={"current": {"temperature_2m": 20, "relative_humidity_2m": 50, "wind_speed_10m": 12}}),
    ])
    import asyncio
    assert asyncio.run(weather_service.get_weather("Munich")).city == "München"


def test_ambiguous_search_returns_choices(mock_upstream):
    responses, _ = mock_upstream
    responses.append(httpx.Response(200, json={"results": [
        {"name": "Springfield", "latitude": 1, "longitude": 2},
        {"name": "Springfield", "latitude": 3, "longitude": 4},
    ]}))
    import asyncio
    with pytest.raises(AmbiguousLocationError) as error:
        asyncio.run(weather_service.get_weather("Springfield"))
    assert len(error.value.locations) == 2


def test_no_country_match(mock_upstream):
    responses, _ = mock_upstream
    responses.append(httpx.Response(200, json={"results": [{"name": "London", "country": "United Kingdom", "country_code": "GB"}]}))
    import asyncio
    with pytest.raises(LocationNotFoundError):
        asyncio.run(weather_service.get_weather("London", country="US"))


@pytest.mark.parametrize("response, error", [
    (httpx.Response(503), WeatherServiceError),
    (httpx.Response(200, text="invalid json"), WeatherServiceError),
    (httpx.ReadTimeout("timeout"), WeatherTimeoutError),
])
def test_upstream_errors(mock_upstream, response, error):
    responses, _ = mock_upstream
    responses.append(response)
    import asyncio
    with pytest.raises(error):
        asyncio.run(weather_service.get_weather("London"))
