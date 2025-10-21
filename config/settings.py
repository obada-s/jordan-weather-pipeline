import os
from dataclasses import dataclass
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')  # Database host with default 'localhost'
    DB_PORT: str = os.getenv('DB_PORT', '5432')  # Database port with default PostgreSQL port
    DB_NAME: str = os.getenv('DB_NAME', 'weather_db')  # Database name with default 'weather_db'
    DB_USER: str = os.getenv('DB_USER', 'postgres')  # Database username with default 'postgres'
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', 'password')  # Database password with default 'password'


@dataclass
class APIConfig:
    """OpenWeatherMap API configuration settings"""
    API_KEY: str = os.getenv('OPENWEATHER_API_KEY')  # API key from environment variables
    BASE_URL: str = os.getenv('OPENWEATHER_BASE_URL')  # OpenWeatherMap API base URL -- https://api.openweathermap.org/data/2.5
    TIMEOUT: int = os.getenv('REQUEST_TIMEOUT')  # Request timeout in seconds
    MAX_RETRIES: int = os.getenv('MAX_RETRIES')  # Maximum number of retry attempts for failed requests
    UNITS: str = os.getenv('DEFAULT_UNITS') # Temperature units: metric for Celsius
    LANGUAGE: str = os.getenv('DEFAULT_LANGUAGE')  # Language for weather descriptions


@dataclass
class CitiesConfig:
    """Jordanian cities monitoring configuration"""
    JORDANIAN_CITIES: List[dict] = None  # List of cities to monitor

    def __post_init__(self):
        """
        Initialize cities list if not provided
        This method runs automatically after the class is initialized
        """
        if self.JORDANIAN_CITIES is None:
            self.JORDANIAN_CITIES = [
                {
                    "name": "Al Jubayhah",
                    "lat": 32.048304,
                    "lon": 35.883284
                }
            ]


@dataclass
class AirflowConfig:
    """Apache Airflow configuration settings"""
    DAG_NAME: str = "jordan_weather_pipeline"  # Name of the Airflow DAG
    SCHEDULE_INTERVAL: str = "@daily"  # How often the pipeline runs: daily
    DEFAULT_RETRIES: int = 2  # Number of retries for failed tasks
    RETRY_DELAY: int = 300  # Delay between retries in seconds (5 minutes)


@dataclass
class ProjectConfig:
    """General project configuration settings"""
    PROJECT_NAME: str = "Jordan Weather Pipeline"  # Name of the project
    VERSION: str = "1.0.0"  # Project version
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')  # Logging level
    DATA_PATH: str = os.getenv('DATA_PATH', './data')  # Path for storing data files

    def validate_config(self):
        """
        Validate essential project configuration
        This method checks if all required settings are properly configured
        """
        # Check if API key is provided
        if not APIConfig().API_KEY:
            raise ValueError(
                "❌ OPENWEATHER_API_KEY not found in .env file\n"
                "🔑 Get a free API key from: https://home.openweathermap.org/api_keys"
            )

        # Create data directory if it doesn't exist
        # exist_ok=True prevents errors if directory already exists
        os.makedirs(self.DATA_PATH, exist_ok=True)
        print(f"✅ Project settings ready - {self.PROJECT_NAME} v{self.VERSION}")


# Create configuration instances
# These objects can be imported and used throughout the project
db_config = DatabaseConfig()
api_config = APIConfig()
cities_config = CitiesConfig()
airflow_config = AirflowConfig()
project_config = ProjectConfig()


def setup_project():
    """
    Initialize project and validate all configurations
    Returns a dictionary with all configuration objects for easy access
    """
    project_config.validate_config()
    return {
        'db': db_config,
        'api': api_config,
        'cities': cities_config,
        'airflow': airflow_config,
        'project': project_config
    }