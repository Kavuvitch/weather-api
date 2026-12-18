import httpx

url = "https://geocoding-api.open-meteo.com/v1/search"

response = httpx.get(url, params={
    "name": "Moscow",
    "count": 1
})

print(response.status_code)
print(response.json())

data = response.json()

latitude = data["results"][0]["latitude"]
longitude = data["results"][0]["longitude"]

print(latitude)
print(longitude)

weather_url = "https://api.open-meteo.com/v1/forecast"

weather_response = httpx.get(weather_url, params={
    "latitude": latitude,
    "longitude": longitude,
    "current": "temperature_2m"
})

weather_data = weather_response.json()

temperature = weather_data["current"]["temperature_2m"]

print(temperature)