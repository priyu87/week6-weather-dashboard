"""
Weather Dashboard Application Package
A comprehensive weather application using external APIs.
"""

__version__ = "1.0.0"
__author__ = "Weather Dashboard Team"
__description__ = "Weather application with API integration"

from .config import Config
from .weather_api import WeatherAPI
from .weather_parser import WeatherParser
from .weather_display import WeatherDisplay

__all__ = ['Config', 'WeatherAPI', 'WeatherParser', 'WeatherDisplay']