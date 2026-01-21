"""
Weather API client module.
Handles all API interactions with caching and error handling.
"""

import requests
import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
import time
from typing import Optional, Dict, List, Any, Tuple
import sys

from .config import Config

class WeatherAPI:
    """Handles all weather API interactions with caching."""
    
    def __init__(self):
        """Initialize the API client."""
        self.api_key = Config.OPENWEATHER_API_KEY
        self.base_url = Config.OPENWEATHER_BASE_URL
        self.geo_url = Config.OPENWEATHER_GEO_URL
        self.timeout = Config.API_TIMEOUT
        self.cache_duration = Config.CACHE_DURATION
        
        # Alternative API configuration
        self.weather_api_key = Config.WEATHERAPI_API_KEY
        self.weather_api_url = Config.WEATHERAPI_BASE_URL
        
        if not self.api_key:
            print("⚠️  Warning: OpenWeatherMap API key not found.")
            print("   Please add OPENWEATHER_API_KEY to your .env file")
            print("   Get a free key from: https://openweathermap.org/api")
    
    def _get_cache_key(self, endpoint: str, params: Dict) -> str:
        """Generate a cache key from endpoint and parameters."""
        # Remove API key from params for cache key
        cache_params = params.copy()
        cache_params.pop('appid', None)
        cache_params.pop('key', None)
        
        # Create hash
        key_string = f"{endpoint}:{json.dumps(cache_params, sort_keys=True)}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _get_cached_data(self, cache_key: str) -> Optional[Dict]:
        """Get data from cache if valid."""
        cache_file = Config.CACHE_DIR / f"{cache_key}.json"
        
        if cache_file.exists():
            try:
                # Check if cache is still valid
                cache_time = cache_file.stat().st_mtime
                current_time = time.time()
                
                if current_time - cache_time < self.cache_duration:
                    with open(cache_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    # Add cache info to response
                    if isinstance(data, dict):
                        data['_cached'] = True
                        data['_cache_time'] = datetime.fromtimestamp(cache_time).isoformat()
                        data['_cache_age'] = int(current_time - cache_time)
                    
                    return data
            except (json.JSONDecodeError, IOError):
                # If cache file is corrupted, ignore it
                pass
        
        return None
    
    def _save_to_cache(self, cache_key: str, data: Dict):
        """Save data to cache."""
        cache_file = Config.CACHE_DIR / f"{cache_key}.json"
        try:
            # Remove cache metadata before saving
            save_data = data.copy()
            save_data.pop('_cached', None)
            save_data.pop('_cache_time', None)
            save_data.pop('_cache_age', None)
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
        except (IOError, TypeError) as e:
            print(f"⚠️  Warning: Could not save to cache: {e}")
    
    def _make_request(self, url: str, params: Dict, use_cache: bool = True) -> Optional[Dict]:
        """Make API request with error handling and caching."""
        cache_key = self._get_cache_key(url, params) if use_cache else None
        
        # Try cache first
        if use_cache and cache_key:
            cached_data = self._get_cached_data(cache_key)
            if cached_data:
                return cached_data
        
        try:
            # Add API key if not present
            if 'api.openweathermap.org' in url and 'appid' not in params:
                params['appid'] = self.api_key
            elif 'api.weatherapi.com' in url and 'key' not in params:
                params['key'] = self.weather_api_key
            
            # Make the request
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()  # Raise exception for bad status codes
            
            data = response.json()
            
            # Save to cache
            if use_cache and cache_key:
                self._save_to_cache(cache_key, data)
            
            return data
            
        except requests.exceptions.Timeout:
            print("⏱️  Error: Request timed out. Please try again.")
        except requests.exceptions.ConnectionError:
            print("🌐 Error: Network connection error. Check your internet.")
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code
            if status_code == 401:
                print("🔑 Error: Invalid API key. Please check your .env file.")
            elif status_code == 404:
                print("📍 Error: City not found. Please check the spelling.")
            elif status_code == 429:
                print("🚫 Error: API rate limit exceeded. Using cached data if available.")
            else:
                print(f"⚠️  Error: API request failed with status {status_code}")
        except json.JSONDecodeError:
            print("📄 Error: Invalid JSON response from API.")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
        
        return None
    
    # OpenWeatherMap API Methods
    def get_current_weather(self, city: str, country_code: str = None, 
                           units: str = 'metric') -> Optional[Dict]:
        """Get current weather for a city."""
        query = city
        if country_code:
            query = f"{city},{country_code}"
        
        params = {
            'q': query,
            'units': units
        }
        
        url = f"{self.base_url}/weather"
        return self._make_request(url, params)
    
    def get_weather_forecast(self, city: str, country_code: str = None,
                            units: str = 'metric', days: int = 5) -> Optional[Dict]:
        """Get weather forecast for a city."""
        query = city
        if country_code:
            query = f"{city},{country_code}"
        
        params = {
            'q': query,
            'units': units,
            'cnt': days * 8  # 3-hour intervals for 5 days
        }
        
        url = f"{self.base_url}/forecast"
        return self._make_request(url, params)
    
    def get_daily_forecast(self, city: str, country_code: str = None,
                          units: str = 'metric', days: int = 5) -> Optional[Dict]:
        """Get daily forecast for a city (requires One Call API 3.0)."""
        # First get coordinates
        coords = self.get_coordinates(city, country_code)
        if not coords:
            return None
        
        lat, lon = coords['lat'], coords['lon']
        
        params = {
            'lat': lat,
            'lon': lon,
            'units': units,
            'exclude': 'current,minutely,hourly,alerts',
            'cnt': days
        }
        
        url = f"{self.base_url}/forecast/daily"
        return self._make_request(url, params)
    
    def get_coordinates(self, city: str, country_code: str = None) -> Optional[Dict]:
        """Get coordinates for a city."""
        query = city
        if country_code:
            query = f"{city},{country_code}"
        
        params = {'q': query, 'limit': 1}
        url = f"{self.geo_url}/direct"
        
        data = self._make_request(url, params)
        if data and isinstance(data, list) and len(data) > 0:
            return {
                'lat': data[0]['lat'],
                'lon': data[0]['lon'],
                'name': data[0]['name'],
                'country': data[0]['country']
            }
        return None
    
    def search_cities(self, query: str, limit: int = 5) -> List[Dict]:
        """Search for cities by name."""
        params = {'q': query, 'limit': limit}
        url = f"{self.geo_url}/direct"
        
        data = self._make_request(url, params)
        if data and isinstance(data, list):
            return [
                {
                    'name': city['name'],
                    'country': city['country'],
                    'state': city.get('state', ''),
                    'lat': city['lat'],
                    'lon': city['lon']
                }
                for city in data
            ]
        return []
    
    # Alternative API (WeatherAPI.com) - for fallback or additional features
    def get_current_weather_alt(self, city: str, days: int = 5) -> Optional[Dict]:
        """Get current weather and forecast using WeatherAPI.com."""
        if not self.weather_api_key:
            return None
        
        params = {
            'q': city,
            'days': days,
            'aqi': 'no',
            'alerts': 'no'
        }
        
        url = f"{self.weather_api_url}/forecast.json"
        return self._make_request(url, params)
    
    def get_historical_weather(self, city: str, date: str) -> Optional[Dict]:
        """Get historical weather data."""
        if not self.weather_api_key:
            return None
        
        params = {
            'q': city,
            'dt': date,
            'aqi': 'no'
        }
        
        url = f"{self.weather_api_url}/history.json"
        return self._make_request(url, params)
    
    def get_air_quality(self, city: str) -> Optional[Dict]:
        """Get air quality data."""
        if not self.weather_api_key:
            return None
        
        params = {'q': city, 'aqi': 'yes'}
        url = f"{self.weather_api_url}/current.json"
        
        data = self._make_request(url, params)
        if data and 'current' in data and 'air_quality' in data['current']:
            return data['current']['air_quality']
        return None
    
    def clear_cache(self):
        """Clear all cached data."""
        cache_files = list(Config.CACHE_DIR.glob("*.json"))
        for cache_file in cache_files:
            try:
                cache_file.unlink()
            except:
                pass
        return len(cache_files)
    
    def get_cache_info(self) -> Dict:
        """Get cache statistics."""
        cache_files = list(Config.CACHE_DIR.glob("*.json"))
        total_size = sum(f.stat().st_size for f in cache_files)
        
        return {
            'files': len(cache_files),
            'total_size': total_size,
            'size_mb': total_size / (1024 * 1024),
            'cache_dir': str(Config.CACHE_DIR)
        }