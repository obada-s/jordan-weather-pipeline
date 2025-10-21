import requests
import pandas as pd
from typing import Dict, List, Optional
import logging
from datetime import datetime
import time
import json

from config.settings import APIConfig, CitiesConfig


# Setup logging
logger = logging.getLogger(__name__)


class WeatherExtractor:
    """
    Main class responsible for extracting weather data from OpenWeatherMap API
    """

    def __init__(self):
        self.config = APIConfig
        self.cities = CitiesConfig.JORDANIAN_CITIES
        self.session = requests.Session()
        self._setup_session()

    def _setup_session(self):
        """
        Configure HTTP session with appropriate headers
        """
        self.session.headers.update({
            'User-Agent': 'Jordan-Weather-Monitoring/1.0',
            'Accept': 'application/json',
        })

    def _make_api_request(self, params: Dict) -> Optional[Dict]:
        """
        Execute API request with error handling and retry logic

        Args:
            endpoint: API endpoint (e.g., 'weather')
            params: Request parameters

        Returns:
            JSON data or None if failed
        """
        #url = f"{self.config.BASE_URL}/{endpoint}"
        url = f"{self.config.BASE_URL}"

        for attempt in range(self.config.MAX_RETRIES):
            try:
                logger.info(f"Fetching data from {url} (Attempt {attempt + 1})")

                response = self.session.get(
                    url,
                    params=params,
                    timeout=self.config.TIMEOUT
                )

                # Check if request was successful
                response.raise_for_status()
                logger.info("✅ Data fetched successfully")

                return response.json()

            except requests.exceptions.RequestException as e:
                logger.warning(f"❌ Attempt {attempt + 1} failed: {str(e)}")

                # Wait before retry (Exponential backoff)
                if attempt < self.config.MAX_RETRIES - 1:
                    wait_time = 2 ** attempt  # 1, 2, 4 seconds
                    logger.info(f"⏳ Waiting {wait_time} seconds before retry")
                    time.sleep(wait_time)
                else:
                    logger.error(f"💥 All attempts failed {str(e)}")
                    return None

    def get_current_weather(self, city: Dict) -> Optional[Dict]:
        """
        Get current weather data for a specific city

        Args:
            city: Dictionary containing city data

        Returns:
            Transformed weather data or None if failed
        """
        params = {
            'lat': city['lat'],
            'lon': city['lon'],
            'appid': self.config.API_KEY,
            'units': self.config.UNITS,  # Celsius
            'lang': self.config.LANGUAGE
        }

        logger.info(f"Fetching weather data for {city['name']}")
        raw_data = self._make_api_request(params)

        if raw_data:
            return self._transform_weather_data(raw_data, city)
        return None

    def _transform_weather_data(self, raw_data: Dict, city: Dict) -> Dict:
        """
        Transform raw API data into storage-friendly format

        Args:
            raw_data: Raw data from API
            city: City data

        Returns:
            Structured weather data
        """
        try:
            transformed_data = {
                'city_id': raw_data['id'],
                'city_name': city['name'],
                'latitude': city['lat'],
                'longitude': city['lon'],
                'timestamp': datetime.utcnow().isoformat(),

                # Main weather data
                'temperature': raw_data['main']['temp'],
                'feels_like': raw_data['main']['feels_like'],
                'temp_min': raw_data['main']['temp_min'],
                'temp_max': raw_data['main']['temp_max'],
                'humidity': raw_data['main']['humidity'],
                'pressure': raw_data['main']['pressure'],

                # Wind data
                'wind_speed': raw_data['wind'].get('speed', 0),
                'wind_direction': raw_data['wind'].get('deg', 0),

                # Weather description
                'weather_main': raw_data['weather'][0]['main'],
                'weather_description': raw_data['weather'][0]['description'],
                'weather_icon': raw_data['weather'][0]['icon'],

                # Visibility and clouds
                'visibility': raw_data.get('visibility', 0),
                'cloudiness': raw_data['clouds'].get('all', 0),

                # Sunrise and sunset times
                'sunrise': datetime.utcfromtimestamp(raw_data['sys']['sunrise']).isoformat(),
                'sunset': datetime.utcfromtimestamp(raw_data['sys']['sunset']).isoformat(),

                # Additional data
                'country': raw_data['sys']['country'],
                'timezone': raw_data.get('timezone', 0),
                'data_retrieved_at': datetime.utcnow().isoformat()
            }

            logger.info(f"✅ Successfully transformed data for {city['name']}")
            return transformed_data

        except KeyError as e:
            logger.error(f"💥 Error transforming data for {city['name']}: Key {e} missing")
            return None

    def get_all_cities_weather(self) -> List[Dict]:
        """
        Get weather data for all configured cities

        Returns:
            List of weather data for all cities
        """
        weather_data = []
        successful_cities = 0

        logger.info(f"Starting weather data extraction for {len(self.cities)} cities")

        for city in self.cities:
            city_weather = self.get_current_weather(city)

            if city_weather:
                weather_data.append(city_weather)
                successful_cities += 1
                logger.info(f"✅ Added data for {city['name']}")
            else:
                logger.error(f"❌ Failed to fetch data for {city['name']}")

            # Wait between requests to avoid rate limiting
            time.sleep(1)

        logger.info(f"🎉 Data extraction completed: {successful_cities}/{len(self.cities)} cities")
        return weather_data


# Utility functions for easy use
def extract_weather_data() -> List[Dict]:
    """
    Helper function to extract weather data

    Returns:
        List of weather data for all cities
    """
    extractor = WeatherExtractor()
    return extractor.get_all_cities_weather()


def save_weather_to_json(weather_data: List[Dict], filename: str = None):
    """
    Save weather data to JSON file

    Args:
        weather_data: Weather data to save
        filename: Output filename (optional)
    """
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"weather_data_{timestamp}.json"

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(weather_data, f, ensure_ascii=False, indent=2)

    logger.info(f"💾 Data saved to {filename}")


# Test function
def test_extraction():
    """Test function for extraction process"""

    import logging
    logging.basicConfig(level=logging.INFO)

    try:
        print("🚀 Starting weather data extraction test...")
        weather_data = extract_weather_data()

        if weather_data:
            print(f"✅ Successfully fetched data for {len(weather_data)} cities!")

            # Save sample for inspection
            save_weather_to_json(weather_data, "sample_weather_data.json")
            print("💾 Data saved to sample_weather_data.json")

            # Display sample data
            if weather_data:
                sample = weather_data[0]
                print(f"\n📊 Sample data for Amman:")
                print(f"   🌡️  Temperature: {sample['temperature']}°C")
                print(f"   💧 Humidity: {sample['humidity']}%")
                print(f"   🌬️  Wind Speed: {sample['wind_speed']} m/s")
                print(f"   ☁️  Description: {sample['weather_description']}")

        else:
            print("❌ Failed to fetch any data!")

    except Exception as e:
        print(f"💥 Error during test: {e}")


if __name__ == "__main__":
    test_extraction()