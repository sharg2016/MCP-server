import httpx
from mcp.server import MCPServer

mcp = MCPServer('weather-server')

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

async def fetch_json(
   client: httpx.AsyncClient, url:str, params: dict) -> dict | None:
   try:
      response = await client.get(url, params= params)
      response.raise_for_status()
      return response.json()
   except httpx.HTTPError:
      return None


@mcp.tool()
async def get_weather_forecast(city: str, days: int=3) -> str:
   """ Get current weather and multiday forecast for a city.
   Args:
      city: Name of the city (e.g., "Delhi", "Mumbai", "London").
      days: Number of forecast days between 1 to 7(default is 3).
   """

   city = city.strip()
   if not city:
      return "please provide a valid city name."
      
   if not 1<= days <=7:
      return "please choose forecast days between 1 and 7."

   async with httpx.AsyncClient(timeout=10.0) as client:
      geo_data = await fetch_json(
         client,
         GEOCODING_URL,
         {"name": city, "count": 1}
      )

      if not geo_data or not geo_data.get("results"):
         return f"could not find location for '{city}'."

      location = geo_data["results"][0]
      lat = location["latitude"]
      lon = location["longitude"]
      place = f"{location['name']}, {location.get('country','')}".strip(", ")


      weather_data  = await fetch_json(
         client,
         FORECAST_URL,
         {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "forecast_days": days,
            "timezone": "auto",
         },
      )

      if not weather_data:
         return f"Failed to fetch weather data for {place}."

      current = weather_data.get("current", {})
      daily = weather_data.get("daily",{})
      lines= [
         f"weather for {place}:",
         f"current :{current.get('temperature_2m')}C, Wind:{current.get('wind_speed_10m')} km/h",
         f"\n {days}-Day forecast:"
      ]

      for Date, t_max, t_min, rain in zip(
         daily.get("time" ,[]),
         daily.get("temperature_2m_max" , []),
         daily.get("temperature_2m_min", []),
         daily.get("precipitation_probability_max", []),
      ):
         lines.append(
            f"- {Date}: Min{t_min}C/ Max{t_max}C, Rain chance{rain}%"
         )

      return "\n".join(lines)

if __name__ =="__main__":
   mcp.run()