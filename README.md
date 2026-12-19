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
curl -X POST http://127.0.0.1:8000/cities -H 'Content-Type: application/json' -d '{"name":"London","country":"GB"}'
curl http://127.0.0.1:8000/cities/1/weather
```

`unit` принимает `celsius` (по умолчанию) или `fahrenheit`; скорость ветра возвращается в км/ч. Название сохранённого города должно точно совпадать с названием в результатах геокодирования Open-Meteo; регистр и пробелы по краям не учитываются. Страна задаётся английским названием из Open-Meteo или двухбуквенным кодом ISO 3166-1, например `United Kingdom` или `GB`. Сервис проверяет до 100 результатов. Если в одной стране есть несколько городов с одним названием, используется первый результат Open-Meteo. Для однозначного выбора по региону или координатам потребуется расширить модель данных.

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
curl -X POST http://127.0.0.1:8000/cities -H 'Content-Type: application/json' -d '{"name":"London","country":"GB"}'
curl http://127.0.0.1:8000/cities/1/weather
```

`unit` can be `celsius` (the default) or `fahrenheit`; wind speed is returned in km/h. A saved city's name must exactly match a name in Open-Meteo's geocoding results; letter case and surrounding whitespace are ignored. Specify the country using its English name from Open-Meteo or its two-letter ISO 3166-1 code, such as `United Kingdom` or `GB`. The service checks up to 100 results. If a country has multiple cities with the same name, the first result from Open-Meteo is used. Selecting a location unambiguously by region or coordinates would require extending the data model.

### Tests

```bash
python -m pytest -q
```

The tests use a temporary database and mocked weather-service responses; they do not require access to Open-Meteo.
