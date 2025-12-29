from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import httpx


app = FastAPI(
    title="Weather App", description="Простое приложение для показа текущей погоды"
)

@app.get("/", response_class=HTMLResponse)
async def home():
    """Главная страница с формой для ввода города"""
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
                                <p><strong>🌤️ Описание:</strong> ${data.description}</p>
                                <p><strong>💨 Ветер:</strong> ${data.wind_speed} м/с</p>
                                <p><strong>💧 Влажность:</strong> ${data.humidity}%</p>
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


@app.get("/health")
async def health_check():
    """Health check endpoint для мониторинга"""
    return {"status": "healthy", "service": "weather-app"}


@app.get("/weather/{city}")
async def get_weather(city: str):
    """Получить погоду для указанного города"""
    params = {"q": city, "appid": API_KEY, "units": "metric", "lang": "ru"}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(BASE_URL, params=params)

            if response.status_code == 401:
                raise HTTPException(
                    status_code=500,
                    detail="API ключ не настроен. Создайте файл .env с OPENWEATHER_API_KEY",
                )

            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Город не найден")

            response.raise_for_status()
            data = response.json()

            return {
                "city": data["name"],
                "temperature": round(data["main"]["temp"]),
                "description": data["weather"][0]["description"].title(),
                "wind_speed": data["wind"]["speed"],
                "humidity": data["main"]["humidity"],
            }

        except httpx.RequestError:
            raise HTTPException(
                status_code=500, detail="Ошибка подключения к сервису погоды"
            )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
