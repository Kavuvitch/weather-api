# Weather API

[Русский](#русский) | [English](#english)

## Русский

REST API на FastAPI для текущей погоды и списка сохранённых городов. Данные о погоде и координатах предоставляет [Open-Meteo](https://open-meteo.com/). API не требует ключа, но для работы погоды нужен доступ к интернету.

### Запуск через Docker Compose

```bash
docker compose up --build
```

Откройте http://127.0.0.1:8000/docs для интерактивной документации. Compose хранит SQLite в именованном томе `weather_data`, поэтому данные остаются при пересоздании контейнера. `docker compose down -v` удалит том и данные. При запуске без Compose подключите постоянный том и задайте `DATABASE_URL`.

### Локальный запуск

Нужен Python 3.11 или новее:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

По умолчанию база SQLite создаётся в `./weather.db`. Путь можно изменить через переменную окружения `DATABASE_URL`, например `sqlite:////data/weather.db`. При использовании другого типа СУБД нужно отдельно установить соответствующий драйвер. Таблицы создаются при запуске; для изменения схемы существующей базы потребуются миграции.

### Примеры

```bash
curl 'http://127.0.0.1:8000/weather/current?city=London&unit=fahrenheit'
curl -X POST http://127.0.0.1:8000/cities -H 'Content-Type: application/json' -d '{"name":"London","country":"GB","latitude":51.5085,"longitude":-0.1257}'
curl http://127.0.0.1:8000/cities/1/weather
```

`unit` принимает `celsius` (по умолчанию) или `fahrenheit`; скорость ветра возвращается в км/ч. Используйте `GET /locations?city=London`, чтобы получить варианты с регионом и координатами; можно также указать `country=GB` или английское название страны. Сохраните выбранные координаты вместе с названием и страной. Если `/weather/current` находит несколько мест, он возвращает `409 AMBIGUOUS_LOCATION` со списком вариантов. Если место не найдено, возвращается `404 LOCATION_NOT_FOUND`; отсутствующий ID города даёт `404 CITY_NOT_FOUND`.

При обновлении старой базы столбцы координат добавляются автоматически, а существующие города сохраняются. Для них запрос погоды вернёт `409 COORDINATES_REQUIRED`, пока координаты не заданы через `PATCH /cities/{id}`. Новые города и `PUT` требуют обе координаты; `PATCH` принимает обе координаты вместе и отклоняет `null`. При изменении названия или страны также передайте обе координаты.

### Тесты

```bash
python -m pytest -q
```

Тесты работают с временной базой и подставными ответами сервиса погоды; им не требуется доступ к Open-Meteo.

---

## English

A FastAPI REST API for current weather and a list of saved cities. Weather data and coordinates are provided by [Open-Meteo](https://open-meteo.com/). No API key is required, but an internet connection is needed to retrieve weather data.

### Run with Docker Compose

```bash
docker compose up --build
```

Open http://127.0.0.1:8000/docs for interactive API documentation. Compose stores the SQLite database in the named volume `weather_data`, so data persists when the container is recreated. `docker compose down -v` removes the volume and its data. When running without Compose, mount persistent storage and set `DATABASE_URL`.

### Run locally

Python 3.11 or newer is required:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

By default, the SQLite database is created at `./weather.db`. Set the `DATABASE_URL` environment variable to change its location, for example to `sqlite:////data/weather.db`. To use another database, install its driver separately. Tables are created at startup; changing the schema of an existing database requires migrations.

### Examples

```bash
curl 'http://127.0.0.1:8000/weather/current?city=London&unit=fahrenheit'
curl -X POST http://127.0.0.1:8000/cities -H 'Content-Type: application/json' -d '{"name":"London","country":"GB","latitude":51.5085,"longitude":-0.1257}'
curl http://127.0.0.1:8000/cities/1/weather
```

`unit` can be `celsius` (the default) or `fahrenheit`; wind speed is returned in km/h. Use `GET /locations?city=London` to find candidates with regions and coordinates; optionally filter with `country=GB` or an English country name. Save the selected coordinates with the name and country. If `/weather/current` finds multiple locations, it returns `409 AMBIGUOUS_LOCATION` with the candidates. An unknown place returns `404 LOCATION_NOT_FOUND`; an unknown saved city ID returns `404 CITY_NOT_FOUND`.

On startup, existing databases are upgraded with coordinate columns and existing cities are preserved. Their weather endpoint returns `409 COORDINATES_REQUIRED` until coordinates are supplied using `PATCH /cities/{id}`. New cities and `PUT` require both coordinates; `PATCH` accepts both together and rejects `null`. Include both coordinates when changing a name or country.

### Tests

```bash
python -m pytest -q
```

The tests use a temporary database and mocked weather-service responses; they do not require access to Open-Meteo.
