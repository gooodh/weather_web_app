from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import httpx

app = FastAPI(
    title="Weather App",
    description="Простое приложение для показа текущей погоды (Open-Meteo)",
)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


@app.get("/", response_class=HTMLResponse)
async def home():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Погода</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
            .weather-card { background: #f0f8ff; padding: 20px; border-radius: 10px; margin: 20px 0; }
            input, button { padding: 10px; margin: 5px; font-size: 16px; }
            button { background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; }
            button:hover { background: #0056b3; }
        </style>
    </head>
    <body>
        <h1>🌤️ Текущая погода</h1>
        <form onsubmit="getWeather(event)">
            <input type="text" id="city" placeholder="Введите название города" required>
            <button type="submit">Получить погоду</button>
        </form>
        <div id="weather-result"></div>

        <script>
            async function getWeather(event) {
                event.preventDefault();
                const city = document.getElementById('city').value;
                const resultDiv = document.getElementById('weather-result');

                try {
                    const response = await fetch(`/weather/${city}`);
                    const data = await response.json();

                    if (response.ok) {
                        resultDiv.innerHTML = `
                            <div class="weather-card">
                                <h2>🏙️ ${data.city}</h2>
                                <p><strong>🌡️ Температура:</strong> ${data.temperature}°C</p>
                                <p><strong>💨 Ветер:</strong> ${data.wind_speed} м/с</p>
                                <p><strong>🧭 Направление ветра:</strong> ${data.wind_direction}°</p>
                            </div>
                        `;
                    } else {
                        resultDiv.innerHTML = `<p style="color: red;">Ошибка: ${data.detail}</p>`;
                    }
                } catch (error) {
                    resultDiv.innerHTML = `<p style="color: red;">Ошибка сети: ${error.message}</p>`;
                }
            }
        </script>
    </body>
    </html>
    """
    return html_content


@app.get("/weather/{city}")
async def get_weather(city: str):
    async with httpx.AsyncClient() as client:
        # 1. Геокодирование города
        geo_params = {"name": city, "count": 1, "language": "ru", "format": "json"}

        geo_response = await client.get(GEOCODING_URL, params=geo_params)

        if geo_response.status_code != 200:
            raise HTTPException(status_code=500, detail="Ошибка сервиса геокодирования")

        geo_data = geo_response.json()
        results = geo_data.get("results")

        if not results:
            raise HTTPException(status_code=404, detail="Город не найден")

        location = results[0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        city_name = location["name"]

        # 2. Получение текущей погоды
        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": "true",
            "windspeed_unit": "ms",
        }

        weather_response = await client.get(WEATHER_URL, params=weather_params)

        if weather_response.status_code != 200:
            raise HTTPException(status_code=500, detail="Ошибка сервиса погоды")

        weather_data = weather_response.json()
        current = weather_data.get("current_weather")

        if not current:
            raise HTTPException(status_code=500, detail="Нет данных о текущей погоде")

        return {
            "city": city_name,
            "temperature": round(current["temperature"]),
            "wind_speed": current["windspeed"],
            "wind_direction": current["winddirection"],
        }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
