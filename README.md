# Weather API

REST API на FastAPI для текущей погоды и списка сохранённых городов. Данные о погоде и координатах предоставляет [Open-Meteo](https://open-meteo.com/). API не требует ключа, но для работы погоды нужен доступ к интернету.

## Запуск через Docker Compose

```bash
docker compose up --build
```

Откройте http://127.0.0.1:8000/docs для интерактивной документации. Compose хранит SQLite в именованном томе `weather_data`, поэтому данные остаются при пересоздании контейнера. `docker compose down -v` удалит том и данные. При запуске без Compose подключите постоянный том и задайте `DATABASE_URL`.

## Локальный запуск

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

## Примеры

```bash
curl 'http://127.0.0.1:8000/weather/current?city=London&unit=fahrenheit'
curl -X POST http://127.0.0.1:8000/cities -H 'Content-Type: application/json' -d '{"name":"London","country":"GB"}'
curl http://127.0.0.1:8000/cities/1/weather
```

`unit` принимает `celsius` (по умолчанию) или `fahrenheit`; скорость ветра возвращается в км/ч. Название сохранённого города должно точно совпадать с названием в результатах геокодирования Open-Meteo; регистр и пробелы по краям не учитываются. Страна задаётся английским названием из Open-Meteo или двухбуквенным кодом ISO 3166-1, например `United Kingdom` или `GB`. Сервис проверяет до 100 результатов. Если в одной стране есть несколько городов с одним названием, используется первый результат Open-Meteo. Для однозначного выбора по региону или координатам потребуется расширить модель данных.

## Тесты

```bash
python -m pytest -q
```

Тесты работают с временной базой и подставными ответами сервиса погоды; им не требуется доступ к Open-Meteo.
