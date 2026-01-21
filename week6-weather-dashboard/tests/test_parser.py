"""
Unit tests for the WeatherParser module.
"""

import unittest
from datetime import datetime
from weather_app.weather_parser import (
    WeatherParser, CurrentWeather, ForecastDay,
    WeatherCondition, TemperatureUnit
)

class TestWeatherParser(unittest.TestCase):
    """Test cases for WeatherParser class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = WeatherParser()
    
    def test_parse_current_weather(self):
        """Test parsing current weather data."""
        test_data = {
            'name': 'London',
            'sys': {'country': 'GB', 'sunrise': 1674460800, 'sunset': 1674496800},
            'main': {
                'temp': 15.5,
                'feels_like': 14.2,
                'humidity': 65,
                'pressure': 1013
            },
            'wind': {'speed': 5.5, 'deg': 180},
            'clouds': {'all': 40},
            'visibility': 10000,
            'weather': [
                {'main': 'Clouds', 'description': 'scattered clouds', 'icon': '03d'}
            ],
            'dt': 1674475200
        }
        
        weather = self.parser.parse_current_weather(test_data, 'metric')
        
        self.assertIsInstance(weather, CurrentWeather)
        self.assertEqual(weather.location, 'London')
        self.assertEqual(weather.country, 'GB')
        self.assertEqual(weather.temperature, 15.5)
        self.assertEqual(weather.humidity, 65)
        self.assertEqual(weather.pressure, 1013)
        self.assertEqual(weather.visibility, 10)  # Converted to km
        self.assertEqual(len(weather.conditions), 1)
        self.assertEqual(weather.conditions[0].main, 'Clouds')
        self.assertEqual(weather.unit, TemperatureUnit.CELSIUS)
    
    def test_parse_forecast(self):
        """Test parsing forecast data."""
        test_data = {
            'list': [
                {
                    'dt': 1674475200,  # Day 1
                    'main': {'temp': 15, 'humidity': 60, 'pressure': 1012},
                    'wind': {'speed': 5.0},
                    'weather': [{'main': 'Clouds', 'description': 'scattered clouds'}],
                    'pop': 0.2
                },
                {
                    'dt': 1674482400,  # Same day, different time
                    'main': {'temp': 16, 'humidity': 65, 'pressure': 1011},
                    'wind': {'speed': 5.5},
                    'weather': [{'main': 'Clouds', 'description': 'broken clouds'}],
                    'pop': 0.3
                },
                {
                    'dt': 1674568800,  # Day 2
                    'main': {'temp': 14, 'humidity': 70, 'pressure': 1010},
                    'wind': {'speed': 4.5},
                    'weather': [{'main': 'Rain', 'description': 'light rain'}],
                    'pop': 0.8
                }
            ]
        }
        
        forecast = self.parser.parse_forecast(test_data)
        
        self.assertIsInstance(forecast, list)
        self.assertGreater(len(forecast), 0)
        
        for day in forecast:
            self.assertIsInstance(day, ForecastDay)
            self.assertIsInstance(day.date, datetime)
            self.assertIsInstance(day.temp_min, float)
            self.assertIsInstance(day.temp_max, float)
            self.assertIsInstance(day.humidity, int)
            self.assertIsInstance(day.pop, float)
    
    def test_convert_temperature(self):
        """Test temperature conversion."""
        # Celsius to Fahrenheit
        fahrenheit = self.parser.convert_temperature(0, 'celsius', 'fahrenheit')
        self.assertAlmostEqual(fahrenheit, 32.0)
        
        # Fahrenheit to Celsius
        celsius = self.parser.convert_temperature(32, 'fahrenheit', 'celsius')
        self.assertAlmostEqual(celsius, 0.0)
        
        # Celsius to Kelvin
        kelvin = self.parser.convert_temperature(0, 'celsius', 'kelvin')
        self.assertAlmostEqual(kelvin, 273.15)
        
        # Kelvin to Celsius
        celsius = self.parser.convert_temperature(273.15, 'kelvin', 'celsius')
        self.assertAlmostEqual(celsius, 0.0)
    
    def test_get_wind_direction(self):
        """Test wind direction conversion."""
        self.assertEqual(self.parser.get_wind_direction(0), 'N')
        self.assertEqual(self.parser.get_wind_direction(90), 'E')
        self.assertEqual(self.parser.get_wind_direction(180), 'S')
        self.assertEqual(self.parser.get_wind_direction(270), 'W')
        self.assertEqual(self.parser.get_wind_direction(45), 'NE')
    
    def test_get_uv_index_level(self):
        """Test UV index level determination."""
        level, advice = self.parser.get_uv_index_level(1)
        self.assertEqual(level, 'Low')
        
        level, advice = self.parser.get_uv_index_level(6)
        self.assertEqual(level, 'High')
        
        level, advice = self.parser.get_uv_index_level(11)
        self.assertEqual(level, 'Extreme')
    
    def test_get_air_quality_level(self):
        """Test air quality level determination."""
        level, description = self.parser.get_air_quality_level(1)
        self.assertEqual(level, 'Good')
        
        level, description = self.parser.get_air_quality_level(3)
        self.assertEqual(level, 'Moderate')
        
        level, description = self.parser.get_air_quality_level(5)
        self.assertEqual(level, 'Very Poor')
        
        level, description = self.parser.get_air_quality_level(6)
        self.assertEqual(level, 'Unknown')

if __name__ == '__main__':
    unittest.main()