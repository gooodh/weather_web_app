# 🌤️ Weather App
![grafana](temp/screenshot_1.png)


Простое приложение на FastAPI для отображения текущей погоды.
С мониторингом **Grafana** и **health check**
## Запуск с Docker Compose

1. Запустите все сервисы:
```bash
docker-compose up -d
```

2. Откройте приложение: http://localhost:8080
3. Откройте Grafana: http://localhost:3000 (admin/admin123)
4. Откройте Prometheus: http://localhost:9090

## Мониторинг

Настроен полный стек мониторинга:

- **Prometheus** (порт 9090) - сбор метрик
- **Blackbox Exporter** (порт 9115) - HTTP-проверки доступности
- **Grafana** (порт 3000) - визуализация метрик


### Проверяемые endpoints

- `http://weather-app:8080/` - главная страница
- `http://weather-app:8080/health` - health check

## Локальная разработка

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
- `GET /health` - Health check для мониторинга
- `GET /weather/{city}` - JSON с данными о погоде для указанного города

## Примеры запросов

```bash
curl http://localhost:8080/weather/Москва
curl http://localhost:8080/health
```
