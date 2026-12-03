# Weather API

Небольшой сервис на FastAPI: получает текущую погоду по координатам через
Open-Meteo и кеширует ответ на 10 минут.

## Стек

- Python 3
- FastAPI
- httpx
- pytest

## Запуск

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Открыть http://127.0.0.1:8000/docs

Пример запроса:

```
GET /weather?lat=55.75&lon=37.61
```

## Тесты

```bash
pytest
```

Тесты не ходят в интернет: внешний сервис подменяется заглушкой.

## Что проверяется

- health-check;
- валидация координат;
- успешный ответ;
- ошибка внешнего сервиса;
- работа кеша.
