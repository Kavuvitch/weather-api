
class AppError(Exception):
    status_code = 500
    error_code = "INTERNAL_ERROR"
    default_message = "Internal server error"

    def __init__(self, message: str | None = None):
        self.message = message or self.default_message
        super().__init__(self.message)


class CityNotFoundError(AppError):
    status_code = 404
    error_code = "CITY_NOT_FOUND"
    default_message = "City not found"


class WeatherServiceError(AppError):
    status_code = 502
    error_code = "WEATHER_SERVICE_ERROR"
    default_message = "Weather service returned an error"


class WeatherTimeoutError(AppError):
    status_code = 504
    error_code = "WEATHER_TIMEOUT"
    default_message = "Weather service timed out"


class DatabaseError(AppError):
    status_code = 500
    error_code = "DATABASE_ERROR"
    default_message = "Database operation failed"


class LocationNotFoundError(AppError):
    status_code = 404
    error_code = "LOCATION_NOT_FOUND"
    default_message = "Location not found"


class AmbiguousLocationError(AppError):
    status_code = 409
    error_code = "AMBIGUOUS_LOCATION"
    default_message = "Multiple locations found; choose a location"

    def __init__(self, locations):
        super().__init__()
        self.locations = locations


class CoordinatesRequiredError(AppError):
    status_code = 409
    error_code = "COORDINATES_REQUIRED"
    default_message = "Set latitude and longitude for this saved city"
