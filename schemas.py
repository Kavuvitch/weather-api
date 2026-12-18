
from pydantic import BaseModel, Field, field_validator
from enum import Enum


class TemperatureUnit(str, Enum):
    CELSIUS = "celsius"
    FAHRENHEIT = "fahrenheit"


class WeatherResponse(BaseModel):
    city: str
    country: str | None = None

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    temperature: float
    unit: TemperatureUnit

    humidity: int = Field(ge=0, le=100)
    wind_speed: float = Field(ge=0)
    wind_speed_unit: str = "km/h"


class CityCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    country: str = Field(min_length=2, max_length=100)

    @field_validator("name", "country", mode="before")
    @classmethod
    def strip_whitespace(cls, value):
        return value.strip() if isinstance(value, str) else value


class CityResponse(CityCreate):
    id: int

    model_config = {"from_attributes": True}

class CityUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    country: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    @field_validator("name", "country", mode="before")
    @classmethod
    def strip_whitespace(cls, value):
        return value.strip() if isinstance(value, str) else value
