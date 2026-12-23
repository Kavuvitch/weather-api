import httpx
from pydantic import ValidationError

from schemas import TemperatureUnit, WeatherResponse
from exceptions import LocationNotFoundError, AmbiguousLocationError, WeatherServiceError, WeatherTimeoutError

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


async def search_locations(city: str, country: str | None = None):
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(GEO_URL, params={"name": city.strip(), "count": 100, "language": "en"})
            response.raise_for_status()
            locations = response.json().get("results", [])
            if country:
                locations = [loc for loc in locations if country.strip().casefold() in {
                    loc.get("country", "").casefold(), loc.get("country_code", "").casefold()
                }]
            return [{"name": loc["name"], "country": loc.get("country"),
                     "country_code": loc.get("country_code"), "region": loc.get("admin1"),
                     "latitude": loc["latitude"], "longitude": loc["longitude"]} for loc in locations]
    except httpx.TimeoutException as exc:
        raise WeatherTimeoutError() from exc
    except httpx.HTTPError as exc:
        raise WeatherServiceError() from exc
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise WeatherServiceError("Invalid response from weather service") from exc


async def weather_at_location(location: dict, unit: TemperatureUnit = TemperatureUnit.CELSIUS):
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(WEATHER_URL, params={
                "latitude": location["latitude"], "longitude": location["longitude"],
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            })
            response.raise_for_status()
            current = response.json()["current"]
        temperature = current["temperature_2m"]
        if unit == TemperatureUnit.FAHRENHEIT:
            temperature = temperature * 9 / 5 + 32
        return WeatherResponse(city=location["name"], country=location.get("country"),
                               latitude=location["latitude"], longitude=location["longitude"],
                               temperature=round(temperature, 2), unit=unit,
                               humidity=current["relative_humidity_2m"], wind_speed=current["wind_speed_10m"])
    except httpx.TimeoutException as exc:
        raise WeatherTimeoutError() from exc
    except httpx.HTTPError as exc:
        raise WeatherServiceError() from exc
    except (ValueError, KeyError, TypeError, AttributeError, ValidationError) as exc:
        raise WeatherServiceError("Invalid response from weather service") from exc


async def get_weather(city: str, unit: TemperatureUnit = TemperatureUnit.CELSIUS, country: str | None = None):
    locations = await search_locations(city, country)
    if not locations:
        raise LocationNotFoundError(f"Location '{city}' not found")
    if len(locations) > 1:
        raise AmbiguousLocationError(locations)
    return await weather_at_location(locations[0], unit)
