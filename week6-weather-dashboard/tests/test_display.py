"""
Unit tests for the WeatherDisplay module.
"""

import unittest
from unittest.mock import patch
from datetime import datetime
from weather_app.weather_display import WeatherDisplay
from weather_app.weather_parser import CurrentWeather, ForecastDay, WeatherCondition, TemperatureUnit

class TestWeatherDisplay(unittest.TestCase):
    """Test cases for WeatherDisplay class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.display = WeatherDisplay()
    
    def test_print_header(self):
        """Test header printing."""
        with patch('builtins.print') as mock_print:
            self.display.print_header("Test Header", 40)
            mock_print.assert_called_with("=" * 40)
    
    def test_print_success(self):
        """Test success message printing."""
        with patch('builtins.print') as mock_print:
            self.display.print_success("Test success")
            # Should call print with success message
            mock_print.assert_called()
    
    def test_print_error(self):
        """Test error message printing."""
        with patch('builtins.print') as mock_print:
            self.display.print_error("Test error")
            # Should call print with error message
            mock_print.assert_called()
    
    def test_display_current_weather(self):
        """Test current weather display."""
        # Create test weather data
        weather = CurrentWeather(
            location="London",
            country="GB",
            temperature=15.5,
            feels_like=14.2,
            humidity=65,
            pressure=1013,
            wind_speed=5.5,
            wind_direction=180,
            visibility=10,
            clouds=40,
            sunrise=datetime.now(),
            sunset=datetime.now(),
            conditions=[
                WeatherCondition(
                    main="Clouds",
                    description="scattered clouds",
                    icon="03d"
                )
            ],
            timestamp=datetime.now(),
            unit=TemperatureUnit.CELSIUS
        )
        
        with patch('builtins.print') as mock_print:
            self.display.display_current_weather(weather)
            # Should have printed multiple lines
            self.assertGreater(mock_print.call_count, 5)
    
    def test_display_forecast(self):
        """Test forecast display."""
        # Create test forecast data
        forecast_days = [
            ForecastDay(
                date=datetime.now(),
                temp_min=10.0,
                temp_max=15.0,
                temp_day=14.0,
                temp_night=11.0,
                humidity=65,
                pressure=1012,
                wind_speed=5.0,
                conditions=[
                    WeatherCondition(
                        main="Clouds",
                        description="scattered clouds",
                        icon="03d"
                    )
                ],
                pop=0.2
            ),
            ForecastDay(
                date=datetime.now(),
                temp_min=12.0,
                temp_max=17.0,
                temp_day=16.0,
                temp_night=13.0,
                humidity=70,
                pressure=1011,
                wind_speed=4.5,
                conditions=[
                    WeatherCondition(
                        main="Rain",
                        description="light rain",
                        icon="10d"
                    )
                ],
                pop=0.8
            )
        ]
        
        with patch('builtins.print') as mock_print:
            self.display.display_forecast(forecast_days)
            # Should have printed header and forecast lines
            self.assertGreater(mock_print.call_count, len(forecast_days))
    
    def test_display_search_results(self):
        """Test search results display."""
        search_results = [
            {'name': 'London', 'country': 'GB', 'state': '', 'coordinates': '51.5, -0.1'},
            {'name': 'London', 'country': 'CA', 'state': 'Ontario', 'coordinates': '42.9, -81.2'}
        ]
        
        with patch('builtins.print') as mock_print:
            self.display.display_search_results(search_results)
            # Should print each result
            self.assertGreaterEqual(mock_print.call_count, len(search_results))
    
    def test_display_favorites(self):
        """Test favorites display."""
        favorites = [
            {'city': 'London', 'country': 'GB', 'last_viewed': '2024-01-25 10:00:00'},
            {'city': 'Paris', 'country': 'FR', 'last_viewed': '2024-01-24 15:30:00'}
        ]
        
        with patch('builtins.print') as mock_print:
            self.display.display_favorites(favorites)
            # Should print each favorite
            self.assertGreaterEqual(mock_print.call_count, len(favorites))
    
    def test_display_statistics(self):
        """Test statistics display."""
        api_stats = {
            'openweather': True,
            'weatherapi': False,
            'cache_enabled': True
        }
        
        cache_stats = {
            'files': 5,
            'total_size': 10240,
            'size_mb': 0.01,
            'cache_dir': '/tmp/test_cache'
        }
        
        with patch('builtins.print') as mock_print:
            self.display.display_statistics(api_stats, cache_stats)
            # Should print multiple lines of statistics
            self.assertGreater(mock_print.call_count, 5)

if __name__ == '__main__':
    unittest.main()