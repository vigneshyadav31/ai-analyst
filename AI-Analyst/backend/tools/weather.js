// tools/weather.js — look up current weather for a city.
// Uses the free, no-key Open-Meteo API (geocoding + forecast).
import axios from "axios";

export const schema = {
  name: "get_weather",
  description: "Get the current temperature and conditions for a city.",
  parameters: {
    type: "object",
    properties: {
      city: { type: "string", description: "City name, e.g. 'Delhi' or 'London'" },
    },
    required: ["city"],
  },
};

const CODES = {
  0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
  45: "fog", 48: "rime fog", 51: "light drizzle", 61: "light rain",
  63: "rain", 65: "heavy rain", 71: "snow", 80: "rain showers", 95: "thunderstorm",
};

export async function run({ city }) {
  // 1) city -> lat/lon
  const geo = await axios.get("https://geocoding-api.open-meteo.com/v1/search", {
    params: { name: city, count: 1 },
    timeout: 15000,
  });
  const place = geo.data?.results?.[0];
  if (!place) return { error: `Couldn't find a city called "${city}".` };

  // 2) lat/lon -> current weather
  const wx = await axios.get("https://api.open-meteo.com/v1/forecast", {
    params: { latitude: place.latitude, longitude: place.longitude, current_weather: true },
    timeout: 15000,
  });
  const c = wx.data?.current_weather;
  return {
    city: `${place.name}, ${place.country}`,
    temperatureC: c.temperature,
    windKph: c.windspeed,
    conditions: CODES[c.weathercode] ?? "unknown",
  };
}
