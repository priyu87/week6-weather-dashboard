"""
Configuration module for the Weather Dashboard application.
Handles environment variables, settings, and constants.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any

# Load environment variables
load_dotenv()

class Config:
    """Application configuration class."""
    
    # API Configuration
    OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')
    WEATHERAPI_API_KEY = os.getenv('WEATHERAPI_API_KEY', '')
    
    # API Endpoints
    OPENWEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5"
    OPENWEATHER_GEO_URL = "http://api.openweathermap.org/geo/1.0"
    WEATHERAPI_BASE_URL = "http://api.weatherapi.com/v1"
    
    # Application Settings
    DEFAULT_CITY = os.getenv('DEFAULT_CITY', 'London')
    DEFAULT_UNIT = os.getenv('DEFAULT_UNIT', 'metric')  # metric or imperial
    CACHE_DURATION = int(os.getenv('CACHE_DURATION', '600'))  # seconds
    API_TIMEOUT = int(os.getenv('API_TIMEOUT', '10'))  # seconds
    
    # Display Settings
    USE_COLORS = os.getenv('USE_COLORS', 'true').lower() == 'true'
    SHOW_ICONS = os.getenv('SHOW_ICONS', 'true').lower() == 'true'
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / 'data'
    CACHE_DIR = DATA_DIR / 'cache'
    FAVORITES_FILE = DATA_DIR / 'favorites.json'
    
    # Create directories if they don't exist
    DATA_DIR.mkdir(exist_ok=True)
    CACHE_DIR.mkdir(exist_ok=True)
    
    # Weather condition mappings
    WEATHER_ICONS = {
        'clear': '☀️',
        'clouds': '☁️',
        'rain': '🌧️',
        'drizzle': '🌦️',
        'thunderstorm': '⛈️',
        'snow': '❄️',
        'mist': '🌫️',
        'smoke': '💨',
        'haze': '🌫️',
        'dust': '💨',
        'fog': '🌫️',
        'sand': '💨',
        'ash': '💨',
        'squall': '💨',
        'tornado': '🌪️'
    }
    
    # Temperature colors
    TEMP_COLORS = {
        'freezing': '\033[94m',    # Blue
        'cold': '\033[96m',        # Cyan
        'cool': '\033[36m',        # Light Cyan
        'mild': '\033[92m',        # Green
        'warm': '\033[93m',        # Yellow
        'hot': '\033[91m',         # Red
        'reset': '\033[0m'         # Reset
    }
    
    @classmethod
    def validate_config(cls) -> Dict[str, bool]:
        """Validate configuration and return status."""
        validation = {
            'openweather_api': bool(cls.OPENWEATHER_API_KEY),
            'weatherapi_api': bool(cls.WEATHERAPI_API_KEY),
            'data_dir': cls.DATA_DIR.exists(),
            'cache_dir': cls.CACHE_DIR.exists()
        }
        return validation
    
    @classmethod
    def get_api_status(cls) -> str:
        """Get API key status for display."""
        status = []
        if cls.OPENWEATHER_API_KEY:
            status.append("OpenWeatherMap: ✅")
        else:
            status.append("OpenWeatherMap: ❌ (Set OPENWEATHER_API_KEY in .env)")
        
        if cls.WEATHERAPI_API_KEY:
            status.append("WeatherAPI: ✅")
        else:
            status.append("WeatherAPI: ❌ (Optional)")
        
        return "\n".join(status)
    
    @classmethod
    def get_temp_color(cls, temp_c: float) -> str:
        """Get color code for temperature."""
        if not cls.USE_COLORS:
            return ''
        
        if temp_c < -10:
            return cls.TEMP_COLORS['freezing']
        elif temp_c < 0:
            return cls.TEMP_COLORS['cold']
        elif temp_c < 10:
            return cls.TEMP_COLORS['cool']
        elif temp_c < 20:
            return cls.TEMP_COLORS['mild']
        elif temp_c < 30:
            return cls.TEMP_COLORS['warm']
        else:
            return cls.TEMP_COLORS['hot']
    
    @classmethod
    def reset_color(cls) -> str:
        """Get reset color code."""
        return cls.TEMP_COLORS['reset'] if cls.USE_COLORS else ''