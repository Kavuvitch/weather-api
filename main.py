
import time
from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    Depends,
    Query,
    Response,
    Request
)
from pydantic import StringConstraints
from typing import Annotated

from sqlalchemy.orm import Session

from starlette.concurrency import run_in_threadpool

from database import (
    Base,
    engine,
    get_db,
    initialize_database
)

from models import City

from schemas import (
    WeatherResponse,
    TemperatureUnit,
    CityCreate,
    CityUpdate,
    CityResponse
)

from exceptions import CityNotFoundError, CoordinatesRequiredError

from error_handlers import register_error_handlers

from logger import logger

from weather_service import get_weather, search_locations, weather_at_location

import crud


@asynccontextmanager
async def lifespan(app: FastAPI):
    await run_in_threadpool(initialize_database, app.state.db_engine)
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Weather REST API",
    description="REST API for real-time weather information",
    version="1.2.0"
)


app.state.db_engine = engine
register_error_handlers(app)


# MIDDLEWARE

@app.middleware("http")
async def log_requests(
    request: Request,
    call_next
):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)

    except Exception:
        duration = time.perf_counter() - start_time

        logger.error(
            "%s %s | 500 | %.3f s",
            request.method,
            request.url.path,
            duration
        )

        raise

    duration = time.perf_counter() - start_time

    response.headers["X-Process-Time"] = (
        f"{duration:.6f}"
    )

    logger.info(
        "%s %s | %s | %.3f s",
        request.method,
        request.url.path,
        response.status_code,
        duration
    )

    return response


# GENERAL

@app.get("/", tags=["General"])
def home():
    return {"message": "Welcome to Weather API"}


# WEATHER

@app.get(
    "/weather/current",
    response_model=WeatherResponse,
    tags=["Weather"]
)
async def current_weather(
    city: Annotated[str, Query(), StringConstraints(strip_whitespace=True, min_length=2, max_length=100)],
    unit: TemperatureUnit = TemperatureUnit.CELSIUS
):
    return await get_weather(city, unit)


# HELPER

def get_city_or_404(
    city_id: int,
    db: Session = Depends(get_db)
) -> City:

    city = crud.get_city(db, city_id)

    if city is None:
        raise CityNotFoundError(
            f"City with ID {city_id} not found"
        )

    return city


# CREATE

@app.post(
    "/cities",
    response_model=CityResponse,
    status_code=201,
    tags=["Cities"]
)
def create_city(
    city: CityCreate,
    db: Session = Depends(get_db)
):
    return crud.create_city(db, city)


# READ ALL

@app.get(
    "/cities",
    response_model=list[CityResponse],
    tags=["Cities"]
)
def get_cities(
    db: Session = Depends(get_db)
):
    return crud.get_cities(db)


# READ ONE

@app.get(
    "/cities/{city_id}",
    response_model=CityResponse,
    tags=["Cities"]
)
def get_city(
    city: City = Depends(get_city_or_404)
):
    return city


# UPDATE

@app.put(
    "/cities/{city_id}",
    response_model=CityResponse,
    tags=["Cities"]
)
def update_city(
    city_data: CityCreate,
    city: City = Depends(get_city_or_404),
    db: Session = Depends(get_db)
):
    return crud.update_city(db, city, city_data)


# PARTIAL UPDATE

@app.patch(
    "/cities/{city_id}",
    response_model=CityResponse,
    tags=["Cities"]
)
def patch_city(
    city_data: CityUpdate,
    city: City = Depends(get_city_or_404),
    db: Session = Depends(get_db)
):
    return crud.patch_city(db, city, city_data)


# DELETE

@app.delete(
    "/cities/{city_id}",
    status_code=204,
    tags=["Cities"]
)
def delete_city(
    city: City = Depends(get_city_or_404),
    db: Session = Depends(get_db)
):
    crud.delete_city(db, city)

    return Response(status_code=204)


# WEATHER BY CITY ID

@app.get("/locations", tags=["Weather"])
async def find_locations(
    city: Annotated[str, Query(), StringConstraints(strip_whitespace=True, min_length=2, max_length=100)],
    country: str | None = None,
):
    return await search_locations(city, country)


@app.get("/cities/{city_id}/weather", response_model=WeatherResponse, tags=["Cities"])
async def saved_city_weather(
    city: City = Depends(get_city_or_404),
    unit: TemperatureUnit = TemperatureUnit.CELSIUS,
):
    if city.latitude is None or city.longitude is None:
        raise CoordinatesRequiredError()
    return await weather_at_location({"name": city.name, "country": city.country,
                                      "latitude": city.latitude, "longitude": city.longitude}, unit)
