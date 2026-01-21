"""
Unit tests for the WeatherAPI module.
"""

import unittest
from unittest.mock import patch, Mock
import json
from pathlib import Path

from weather_app.weather_api import WeatherAPI
from weather_app.config import Config

class TestWeatherAPI(unittest.TestCase):
    """Test cases for WeatherAPI class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a test API instance
        self.api = WeatherAPI()
        
        # Mock API key
        self.api.api_key = "test_api_key"
        
        # Use test cache directory
        self.test_cache_dir = Path("test_cache")
        self.test_cache_dir.mkdir(exist_ok=True)
        Config.CACHE_DIR = self.test_cache_dir
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Clean up test cache
        import shutil
        if self.test_cache_dir.exists():
            shutil.rmtree(self.test_cache_dir)
    
    @patch('weather_app.weather_api.requests.get')
    def test_get_current_weather_success(self, mock_get):
        """Test successful current weather fetch."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'name': 'London',
            'sys': {'country': 'GB'},
            'main': {'temp': 15.5, 'humidity': 65},
            'weather': [{'main': 'Clouds', 'description': 'scattered clouds'}]
        }
        mock_get.return_value = mock_response
        
        # Call method
        result = self.api.get_current_weather('London')
        
        # Verify
        self.assertIsNotNone(result)
        self.assertEqual(result['name'], 'London')
        mock_get.assert_called_once()
    
    @patch('weather_app.weather_api.requests.get')
    def test_get_current_weather_not_found(self, mock_get):
        """Test city not found error."""
        # Mock 404 response
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception("404 Not Found")
        mock_get.return_value = mock_response
        
        # Call method
        result = self.api.get_current_weather('NonexistentCity')
        
        # Verify
        self.assertIsNone(result)
    
    def test_cache_key_generation(self):
        """Test cache key generation."""
        params = {'q': 'London', 'units': 'metric'}
        cache_key = self.api._get_cache_key('weather', params)
        
        # Cache key should be deterministic
        self.assertEqual(cache_key, self.api._get_cache_key('weather', params))
        
        # Different params should give different keys
        params2 = {'q': 'Paris', 'units': 'metric'}
        cache_key2 = self.api._get_cache_key('weather', params2)
        self.assertNotEqual(cache_key, cache_key2)
    
    def test_cache_operations(self):
        """Test cache save and retrieve."""
        test_key = 'test_cache_key'
        test_data = {'test': 'data'}
        
        # Save to cache
        self.api._save_to_cache(test_key, test_data)
        
        # Check file was created
        cache_file = Config.CACHE_DIR / f"{test_key}.json"
        self.assertTrue(cache_file.exists())
        
        # Retrieve from cache
        cached_data = self.api._get_cached_data(test_key)
        self.assertEqual(cached_data['test'], 'data')
        
        # Should have cache metadata
        self.assertTrue(cached_data['_cached'])
    
    def test_clear_cache(self):
        """Test cache clearing."""
        # Create some cache files
        for i in range(3):
            cache_file = Config.CACHE_DIR / f"test_{i}.json"
            cache_file.write_text('{}')
        
        # Clear cache
        cleared_count = self.api.clear_cache()
        
        # Verify
        self.assertEqual(cleared_count, 3)
        cache_files = list(Config.CACHE_DIR.glob("*.json"))
        self.assertEqual(len(cache_files), 0)
    
    @patch('weather_app.weather_api.requests.get')
    def test_search_cities(self, mock_get):
        """Test city search."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {'name': 'London', 'country': 'GB', 'lat': 51.5, 'lon': -0.1},
            {'name': 'London', 'country': 'CA', 'lat': 42.9, 'lon': -81.2}
        ]
        mock_get.return_value = mock_response
        
        # Call method
        results = self.api.search_cities('London')
        
        # Verify
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]['name'], 'London')
        self.assertEqual(results[0]['country'], 'GB')

if __name__ == '__main__':
    unittest.main()