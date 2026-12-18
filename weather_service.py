
import httpx

from pydantic import ValidationError

from schemas import (
    WeatherResponse,
    TemperatureUnit
)

from exceptions import (
    CityNotFoundError,
    WeatherServiceError,
    WeatherTimeoutError
)

from logger import logger


async def get_weather(
    city: str,
    unit: TemperatureUnit = TemperatureUnit.CELSIUS,
    country: str | None = None
):

    geo_url = (
        "https://geocoding-api.open-meteo.com/v1/search"
    )

    weather_url = (
        "https://api.open-meteo.com/v1/forecast"
    )

    logger.info(
        "Fetching weather for city: %s",
        city
    )

    try:
        async with httpx.AsyncClient(
            timeout=10.0
        ) as client:

            geo_response = await client.get(
                geo_url,
                params={
                    "name": city.strip(),
                    "count": 100,
                    "language": "en"
                }
            )

            geo_response.raise_for_status()

            geo_data = geo_response.json()

            locations = [
                location for location in geo_data.get("results", [])
                if location.get("name", "").casefold() == city.strip().casefold()
            ]

            if country:
                locations = [
                    location for location in locations
                    if country.strip().casefold() in {
                        location.get("country", "").casefold(),
                        location.get("country_code", "").casefold(),
                    }
                ]

            if not locations:
                raise CityNotFoundError(
                    f"City '{city}' not found"
                )

            location = locations[0]

            latitude = location["latitude"]
            longitude = location["longitude"]

            weather_response = await client.get(
                weather_url,
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": (
                        "temperature_2m,"
                        "relative_humidity_2m,"
                        "wind_speed_10m"
                    )
                }
            )

            weather_response.raise_for_status()

            weather_data = weather_response.json()

        current = weather_data["current"]

        temperature = current["temperature_2m"]

        if unit == TemperatureUnit.FAHRENHEIT:
            temperature = temperature * 9 / 5 + 32

        result = WeatherResponse(
            city=location["name"],
            country=location.get("country"),
            latitude=latitude,
            longitude=longitude,
            temperature=round(temperature, 2),
            unit=unit,
            humidity=current["relative_humidity_2m"],
            wind_speed=current["wind_speed_10m"]
        )

        logger.info(
            "Weather received for %s",
            location["name"]
        )

        return result

    except httpx.TimeoutException as exc:
        raise WeatherTimeoutError() from exc

    except httpx.HTTPStatusError as exc:
        raise WeatherServiceError() from exc

    except httpx.RequestError as exc:
        raise WeatherServiceError(
            "Could not connect to weather service"
        ) from exc

    except (
        KeyError,
        ValueError,
        TypeError,
        AttributeError,
        IndexError,
        ValidationError
    ) as exc:
        raise WeatherServiceError(
            "Invalid response from weather service"
        ) from exc
