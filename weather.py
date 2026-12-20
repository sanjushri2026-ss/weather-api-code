
import requests
import os
import time

from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5"

# Cache weather results for 10 minutes
CACHE_DURATION = 600
weather_cache = {}


class WeatherApp:

    def __init__(self):
        self.session = requests.Session()

    def get_weather(self, city):

        city = city.strip()

        if not city:
            print("\nPlease enter a city name.")
            return

        if not API_KEY:
            print("\nAPI key not found!")
            print("Please configure your .env file.")
            return

        # Check cache
        cache_key = city.lower()

        if cache_key in weather_cache:

            cached_data, timestamp = weather_cache[cache_key]

            if time.time() - timestamp < CACHE_DURATION:

                print("\nUsing cached weather data...")
                self.display_weather(cached_data)
                return

        try:

            # Current weather API
            weather_url = f"{BASE_URL}/weather"

            params = {
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            }

            response = self.session.get(
                weather_url,
                params=params,
                timeout=10
            )

            if response.status_code == 401:
                print("\nInvalid or inactive API key.")
                print("Check your key and try again later.")
                return

            elif response.status_code == 404:
                print("\nCity not found!")
                print("Please enter a valid city name.")
                return

            elif response.status_code == 429:
                print("\nAPI request limit exceeded.")
                return

            response.raise_for_status()

            weather_data = response.json()

            # Forecast API
            forecast_url = f"{BASE_URL}/forecast"

            forecast_response = self.session.get(
                forecast_url,
                params=params,
                timeout=10
            )

            forecast_response.raise_for_status()

            forecast_data = forecast_response.json()

            # Combine both JSON responses
            result = {
                "weather": weather_data,
                "forecast": forecast_data
            }

            # Save in cache
            weather_cache[cache_key] = (
                result,
                time.time()
            )

            self.display_weather(result)

        except requests.exceptions.Timeout:

            print("\nRequest timed out.")
            print("Please check your internet connection.")

        except requests.exceptions.ConnectionError:

            print("\nUnable to connect to the weather server.")

        except requests.exceptions.HTTPError as error:

            print("\nWeather API error:", error)

        except requests.exceptions.RequestException as error:

            print("\nRequest failed:", error)

        except ValueError:

            print("\nUnable to read the JSON response.")

        except KeyError:

            print("\nUnexpected API response format.")

    def display_weather(self, data):

        weather = data["weather"]
        forecast = data["forecast"]

        city = weather["name"]
        country = weather["sys"]["country"]

        temperature = weather["main"]["temp"]
        feels_like = weather["main"]["feels_like"]

        humidity = weather["main"]["humidity"]
        pressure = weather["main"]["pressure"]

        condition = weather["weather"][0]["description"]

        wind_speed = weather["wind"]["speed"]

        sunrise = datetime.fromtimestamp(
            weather["sys"]["sunrise"]
        ).strftime("%I:%M %p")

        sunset = datetime.fromtimestamp(
            weather["sys"]["sunset"]
        ).strftime("%I:%M %p")

        print("\n" + "=" * 45)
        print("          REAL-TIME WEATHER REPORT")
        print("=" * 45)

        print(f"\nLocation       : {city}, {country}")
        print(f"Temperature    : {temperature} °C")
        print(f"Feels Like     : {feels_like} °C")
        print(f"Humidity       : {humidity}%")
        print(f"Condition      : {condition.title()}")
        print(f"Wind Speed     : {wind_speed} m/s")
        print(f"Pressure       : {pressure} hPa")
        print(f"Sunrise        : {sunrise}")
        print(f"Sunset         : {sunset}")

        print("\n" + "-" * 45)
        print("             WEATHER FORECAST")
        print("-" * 45)

        # Display next 5 forecast periods
        forecast_list = forecast["list"][:5]

        for item in forecast_list:

            forecast_time = datetime.fromtimestamp(
                item["dt"]
            ).strftime("%d %b, %I:%M %p")

            temp = item["main"]["temp"]

            description = item["weather"][0]["description"]

            humidity_value = item["main"]["humidity"]

            print(f"\nTime       : {forecast_time}")
            print(f"Temperature: {temp} °C")
            print(f"Condition  : {description.title()}")
            print(f"Humidity   : {humidity_value}%")

        print("\n" + "=" * 45)


def main():

    app = WeatherApp()

    print("\n=========================================")
    print("       PYTHON WEATHER APPLICATION")
    print("=========================================")

    while True:

        print("\n1. Check Weather")
        print("2. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            city = input("\nEnter city name: ")

            app.get_weather(city)

        elif choice == "2":

            print("\nThank you for using Weather App!")
            break

        else:

            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()
