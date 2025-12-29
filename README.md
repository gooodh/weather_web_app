# 🌤️ Weather App

Простое приложение на FastAPI для отображения текущей погоды.

## Установка и запуск

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите приложение:
```bash
python main.py
```

3. Откройте браузер и перейдите на http://localhost:8000

## API Endpoints

- `GET /` - Главная страница с формой
- `GET /weather/{city}` - JSON с данными о погоде для указанного города

## Примеры запросов

```bash
curl http://localhost:8000/weather/Москва
curl http://localhost:8000/weather/London
```
