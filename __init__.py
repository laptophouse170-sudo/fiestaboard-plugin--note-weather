"""3x3 weather picture, temperature, rain chance and a 7-day colour strip for the Vestaboard Note."""
import requests
from src.plugins.base import PluginBase, PluginResult

CODES = {"red": "{63}", "orange": "{64}", "yellow": "{65}", "green": "{66}",
         "blue": "{67}", "violet": "{68}", "white": "{69}", "black": "{70}"}
DEFAULTS = {"sunny": "yellow", "partly": "orange", "cloudy": "white",
            "fog": "violet", "rain": "blue", "snow": "green", "storm": "red"}
# Letters: Y sun, C cloud, R rain, S snow, F fog, L lightning, . blank
ART = {"sunny": [".Y.", "YYY", ".Y."], "partly": ["YY.", "YCC", "CCC"],
       "cloudy": [".CC", "CCC", "..."], "fog": ["FFF", "...", "FFF"],
       "rain": ["CCC", "R.R", ".R."], "snow": ["CCC", "S.S", ".S."],
       "storm": ["CCC", ".L.", "L.."]}
LETTERS = {"Y": "sunny", "C": "cloudy", "R": "rain", "S": "snow", "F": "fog", "L": "storm"}


def condition(code):
    if code in (0, 1): return "sunny"
    if code == 2: return "partly"
    if code == 3: return "cloudy"
    if code in (45, 48): return "fog"
    if code in (71, 73, 75, 77, 85, 86): return "snow"
    if code >= 95: return "storm"
    return "rain"


class NoteWeatherPlugin(PluginBase):
    @property
    def plugin_id(self):
        return "note_weather"

    def fetch_data(self):
        try:
            r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=10, params={
                "latitude": self.config.get("latitude", 55.876),
                "longitude": self.config.get("longitude", -4.29),
                "current": "temperature_2m,weather_code",
                "daily": "weather_code,precipitation_probability_max",
                "timezone": "Europe/London", "forecast_days": 8})
            r.raise_for_status()
            return self.render(r.json())
        except Exception as e:
            return PluginResult(available=False, error=str(e))

    def render(self, body):
        colour = {k: CODES.get(self.config.get("colour_" + k), CODES[v]) for k, v in DEFAULTS.items()}
        now, daily = body["current"], body["daily"]
        art = ART[condition(now["weather_code"])]
        temp = f"{round(now['temperature_2m'])}C"
        chance = daily["precipitation_probability_max"][0]
        rain = f"RAIN {chance}%" if chance is not None else ""
        week = "".join(colour[condition(c)] for c in daily["weather_code"][1:8])
        pics = ["".join(colour[LETTERS[ch]] if ch in LETTERS else " " for ch in row) for row in art]
        lines = [f"{pics[0]} {temp:<11}", f"{pics[1]} {rain:<11}", f"{pics[2]} {week}    "]
        return PluginResult(available=True, formatted_lines=lines, data={
            "block": "\n".join(lines), "temp": temp, "rain_chance": str(chance), "week": week})


Plugin = NoteWeatherPlugin
