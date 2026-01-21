"""
Main application module for Weather Dashboard.
Coordinates all components and handles user interaction.
"""

import os
import sys
import json
import csv
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from weather_app.config import Config
from weather_app.weather_api import WeatherAPI
from weather_app.weather_parser import WeatherParser, CurrentWeather, ForecastDay, TemperatureUnit
from weather_app.weather_display import WeatherDisplay

class WeatherDashboard:
    """Main application class for Weather Dashboard."""
    
    def __init__(self):
        """Initialize the weather dashboard."""
        self.api = WeatherAPI()
        self.parser = WeatherParser()
        self.display = WeatherDisplay()
        
        # Application state
        self.current_city = Config.DEFAULT_CITY
        self.current_country = None
        self.current_weather = None
        self.current_forecast = []
        self.current_unit = Config.DEFAULT_UNIT  # 'metric' or 'imperial'
        self.favorites = self._load_favorites()
        self.settings = self._load_settings()
        
        # Update display settings from config
        Config.USE_COLORS = self.settings.get('use_colors', True)
        Config.SHOW_ICONS = self.settings.get('show_icons', True)
        
        # Welcome message
        self._show_welcome()
    
    def _show_welcome(self):
        """Display welcome message and check configuration."""
        self.display.clear_screen()
        
        print("""
╔══════════════════════════════════════════════════╗
║            🌤️ WEATHER DASHBOARD v1.0 🌤️            ║
║           Real-time Weather Information          ║
╚══════════════════════════════════════════════════╝
        """)
        
        # Check configuration
        config_status = Config.validate_config()
        
        if not config_status['openweather_api']:
            self.display.print_error("OpenWeatherMap API key not configured!")
            print("\nTo get started:")
            print("1. Get a free API key from: https://openweathermap.org/api")
            print("2. Copy .env.example to .env")
            print("3. Add your API key: OPENWEATHER_API_KEY=your_key_here")
            print("\nContinuing with limited functionality...")
        
        print("\n" + "=" * 60)
        print(f"Default City: {self.current_city}")
        print(f"Temperature Unit: {'Celsius' if self.current_unit == 'metric' else 'Fahrenheit'}")
        print("=" * 60)
        
        input("\nPress Enter to continue...")
    
    def _load_favorites(self) -> List[Dict]:
        """Load favorite cities from file."""
        try:
            if Config.FAVORITES_FILE.exists():
                with open(Config.FAVORITES_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
        return []
    
    def _save_favorites(self):
        """Save favorite cities to file."""
        try:
            with open(Config.FAVORITES_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.favorites, f, indent=2, ensure_ascii=False)
        except IOError as e:
            self.display.print_error(f"Could not save favorites: {e}")
    
    def _load_settings(self) -> Dict:
        """Load application settings."""
        settings_file = Config.DATA_DIR / 'settings.json'
        default_settings = {
            'unit': 'metric',
            'use_colors': True,
            'show_icons': True,
            'default_city': 'London',
            'cache_duration': 10
        }
        
        try:
            if settings_file.exists():
                with open(settings_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    default_settings.update(loaded_settings)
        except (json.JSONDecodeError, IOError):
            pass
        
        return default_settings
    
    def _save_settings(self):
        """Save application settings."""
        settings_file = Config.DATA_DIR / 'settings.json'
        try:
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except IOError as e:
            self.display.print_error(f"Could not save settings: {e}")
    
    def _update_current_weather(self):
        """Fetch and update current weather data."""
        self.display.display_progress("Fetching weather data")
        
        data = self.api.get_current_weather(
            self.current_city, 
            self.current_country,
            units=self.current_unit
        )
        
        self.display.hide_progress()
        
        if data:
            self.current_weather = self.parser.parse_current_weather(data, self.current_unit)
            if self.current_weather:
                self.display.print_success(f"Weather data updated for {self.current_city}")
                
                # Update favorite's last viewed
                self._update_favorite_viewed(self.current_city, self.current_country)
                
                return True
            else:
                self.display.print_error("Failed to parse weather data")
        else:
            self.display.print_error("Failed to fetch weather data. Using cached data if available.")
        
        return False
    
    def _update_forecast(self):
        """Fetch and update forecast data."""
        self.display.display_progress("Fetching forecast")
        
        data = self.api.get_weather_forecast(
            self.current_city,
            self.current_country,
            units=self.current_unit
        )
        
        self.display.hide_progress()
        
        if data:
            self.current_forecast = self.parser.parse_forecast(data, self.current_unit)
            if self.current_forecast:
                self.display.print_success("Forecast data updated")
                return True
            else:
                self.display.print_error("Failed to parse forecast data")
        else:
            self.display.print_error("Failed to fetch forecast data")
        
        return False
    
    def _update_favorite_viewed(self, city: str, country: str = None):
        """Update last viewed timestamp for favorite city."""
        city_key = f"{city},{country}" if country else city
        
        for fav in self.favorites:
            fav_key = f"{fav['city']},{fav['country']}" if 'country' in fav else fav['city']
            if fav_key == city_key:
                fav['last_viewed'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self._save_favorites()
                break
    
    def _add_to_favorites(self, city: str, country: str = None):
        """Add current city to favorites."""
        city_key = f"{city},{country}" if country else city
        
        # Check if already in favorites
        for fav in self.favorites:
            fav_key = f"{fav['city']},{fav['country']}" if 'country' in fav else fav['city']
            if fav_key == city_key:
                self.display.print_info(f"{city} is already in favorites")
                return
        
        # Add to favorites
        favorite = {
            'city': city,
            'country': country or '',
            'added': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'last_viewed': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.favorites.append(favorite)
        self._save_favorites()
        self.display.print_success(f"Added {city} to favorites")
    
    def _remove_from_favorites(self, index: int):
        """Remove city from favorites by index."""
        if 0 <= index < len(self.favorites):
            city = self.favorites[index]['city']
            del self.favorites[index]
            self._save_favorites()
            self.display.print_success(f"Removed {city} from favorites")
        else:
            self.display.print_error("Invalid favorite index")
    
    def _search_city(self):
        """Search for a city by name."""
        query = input("\nEnter city name (or 'back' to cancel): ").strip()
        
        if query.lower() == 'back':
            return
        
        if not query:
            self.display.print_error("Please enter a city name")
            return
        
        self.display.display_progress("Searching for city")
        results = self.api.search_cities(query)
        self.display.hide_progress()
        
        if results:
            self.display.display_search_results(results)
            
            # Let user select a city
            try:
                choice = input("Select city number (or 'back' to cancel): ").strip()
                
                if choice.lower() == 'back':
                    return
                
                choice_idx = int(choice) - 1
                if 0 <= choice_idx < len(results):
                    selected = results[choice_idx]
                    self.current_city = selected['name']
                    self.current_country = selected['country']
                    
                    # Ask if user wants to add to favorites
                    add_fav = input(f"\nAdd {self.current_city} to favorites? (y/N): ").strip().lower()
                    if add_fav == 'y':
                        self._add_to_favorites(self.current_city, self.current_country)
                    
                    # Fetch weather for selected city
                    self._update_current_weather()
                    self._update_forecast()
                else:
                    self.display.print_error("Invalid selection")
            except ValueError:
                self.display.print_error("Please enter a valid number")
        else:
            self.display.print_info(f"No cities found matching '{query}'")
    
    def _display_current_weather(self):
        """Display current weather information."""
        if not self.current_weather:
            if not self._update_current_weather():
                return
        
        self.display.display_current_weather(self.current_weather, show_details=True)
        
        # Show additional information if available
        self.display.display_progress("Fetching additional data")
        
        # Try to get air quality data
        if self.api.weather_api_key:
            aqi_data = self.api.get_air_quality(self.current_city)
            if aqi_data:
                self.display.display_air_quality(aqi_data)
        
        self.display.hide_progress()
        
        input("\nPress Enter to continue...")
    
    def _display_forecast(self):
        """Display weather forecast."""
        if not self.current_forecast:
            if not self._update_forecast():
                return
        
        unit_char = 'C' if self.current_unit == 'metric' else 'F'
        self.display.display_forecast(self.current_forecast, self.current_unit)
        
        input("\nPress Enter to continue...")
    
    def _manage_favorites(self):
        """Manage favorite cities."""
        while True:
            self.display.clear_screen()
            self.display.display_favorites(self.favorites)
            
            print("\nOptions:")
            print("1. View weather for favorite")
            print("2. Add current city to favorites")
            print("3. Remove favorite")
            print("4. Back to main menu")
            
            choice = input("\nChoose option (1-4): ").strip()
            
            if choice == '1' and self.favorites:
                try:
                    fav_idx = int(input("Enter favorite number: ").strip()) - 1
                    if 0 <= fav_idx < len(self.favorites):
                        fav = self.favorites[fav_idx]
                        self.current_city = fav['city']
                        self.current_country = fav['country'] if fav['country'] else None
                        
                        self._update_current_weather()
                        self._update_forecast()
                        
                        self.display.display_current_weather(self.current_weather)
                        input("\nPress Enter to continue...")
                    else:
                        self.display.print_error("Invalid favorite number")
                except ValueError:
                    self.display.print_error("Please enter a valid number")
            
            elif choice == '2':
                self._add_to_favorites(self.current_city, self.current_country)
                input("\nPress Enter to continue...")
            
            elif choice == '3' and self.favorites:
                try:
                    fav_idx = int(input("Enter favorite number to remove: ").strip()) - 1
                    self._remove_from_favorites(fav_idx)
                    input("\nPress Enter to continue...")
                except ValueError:
                    self.display.print_error("Please enter a valid number")
            
            elif choice == '4':
                break
    
    def _manage_settings(self):
        """Manage application settings."""
        while True:
            self.display.clear_screen()
            self.display.display_settings(self.settings)
            
            choice = input("\nChoose setting to change: ").strip().lower()
            
            if choice == 'back':
                break
            
            try:
                setting_num = int(choice)
                
                if setting_num == 1:
                    # Temperature unit
                    new_unit = input("Enter unit (celsius/fahrenheit): ").strip().lower()
                    if new_unit in ['c', 'celsius']:
                        self.current_unit = 'metric'
                        self.settings['unit'] = 'metric'
                    elif new_unit in ['f', 'fahrenheit']:
                        self.current_unit = 'imperial'
                        self.settings['unit'] = 'imperial'
                    else:
                        self.display.print_error("Invalid unit")
                
                elif setting_num == 2:
                    # Use colors
                    use_colors = input("Use colors? (y/n): ").strip().lower()
                    self.settings['use_colors'] = use_colors == 'y'
                    Config.USE_COLORS = self.settings['use_colors']
                
                elif setting_num == 3:
                    # Show icons
                    show_icons = input("Show icons? (y/n): ").strip().lower()
                    self.settings['show_icons'] = show_icons == 'y'
                    Config.SHOW_ICONS = self.settings['show_icons']
                
                elif setting_num == 4:
                    # Default city
                    new_city = input("Enter default city: ").strip()
                    if new_city:
                        self.settings['default_city'] = new_city
                        self.current_city = new_city
                
                elif setting_num == 5:
                    # Cache duration
                    try:
                        minutes = int(input("Enter cache duration in minutes: ").strip())
                        if minutes > 0:
                            self.settings['cache_duration'] = minutes
                            Config.CACHE_DURATION = minutes * 60
                        else:
                            self.display.print_error("Duration must be positive")
                    except ValueError:
                        self.display.print_error("Please enter a valid number")
                
                else:
                    self.display.print_error("Invalid setting number")
                
                # Save settings
                self._save_settings()
                
            except ValueError:
                self.display.print_error("Please enter a valid number")
    
    def _show_statistics(self):
        """Display application statistics."""
        api_stats = {
            'openweather': bool(Config.OPENWEATHER_API_KEY),
            'weatherapi': bool(Config.WEATHERAPI_API_KEY),
            'cache_enabled': Config.CACHE_DURATION > 0
        }
        
        cache_stats = self.api.get_cache_info()
        
        self.display.display_statistics(api_stats, cache_stats)
        
        input("\nPress Enter to continue...")
    
    def _export_data(self):
        """Export weather data to file."""
        self.display.display_export_options()
        
        choice = input("\nChoose option: ").strip()
        
        if choice == '1' and self.current_weather:
            # Export current weather to CSV
            filename = f"weather_{self.current_city}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            self._export_current_to_csv(filename)
        
        elif choice == '2' and self.current_forecast:
            # Export forecast to CSV
            filename = f"forecast_{self.current_city}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            self._export_forecast_to_csv(filename)
        
        elif choice == '3':
            # Export all data to JSON
            filename = f"weather_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            self._export_all_to_json(filename)
        
        elif choice == '4':
            return
        
        else:
            self.display.print_error("No data available for export")
    
    def _export_current_to_csv(self, filename: str):
        """Export current weather data to CSV."""
        try:
            export_dir = Config.DATA_DIR / 'exports'
            export_dir.mkdir(exist_ok=True)
            
            filepath = export_dir / filename
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Write header
                writer.writerow(['Field', 'Value', 'Unit'])
                
                # Write data
                if self.current_weather:
                    weather = self.current_weather
                    writer.writerow(['City', weather.location, ''])
                    writer.writerow(['Country', weather.country, ''])
                    writer.writerow(['Temperature', weather.temperature, '°C'])
                    writer.writerow(['Feels Like', weather.feels_like, '°C'])
                    writer.writerow(['Humidity', weather.humidity, '%'])
                    writer.writerow(['Pressure', weather.pressure, 'hPa'])
                    writer.writerow(['Wind Speed', weather.wind_speed, 'km/h'])
                    writer.writerow(['Visibility', weather.visibility, 'km'])
                    writer.writerow(['Conditions', weather.conditions[0].description, ''])
                    writer.writerow(['Timestamp', weather.timestamp.isoformat(), ''])
            
            self.display.print_success(f"Data exported to {filepath}")
            
        except IOError as e:
            self.display.print_error(f"Could not export data: {e}")
    
    def _export_forecast_to_csv(self, filename: str):
        """Export forecast data to CSV."""
        try:
            export_dir = Config.DATA_DIR / 'exports'
            export_dir.mkdir(exist_ok=True)
            
            filepath = export_dir / filename
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Write header
                writer.writerow(['Date', 'Min Temp (°C)', 'Max Temp (°C)', 'Condition', 'Humidity (%)', 'Rain Chance (%)'])
                
                # Write data
                for day in self.current_forecast:
                    writer.writerow([
                        day.date.strftime('%Y-%m-%d'),
                        day.temp_min,
                        day.temp_max,
                        day.conditions[0].description if day.conditions else 'Unknown',
                        day.humidity,
                        day.pop * 100
                    ])
            
            self.display.print_success(f"Forecast exported to {filepath}")
            
        except IOError as e:
            self.display.print_error(f"Could not export forecast: {e}")
    
    def _export_all_to_json(self, filename: str):
        """Export all data to JSON."""
        try:
            export_dir = Config.DATA_DIR / 'exports'
            export_dir.mkdir(exist_ok=True)
            
            filepath = export_dir / filename
            
            data = {
                'timestamp': datetime.now().isoformat(),
                'city': self.current_city,
                'country': self.current_country,
                'current_weather': self.current_weather.to_dict() if self.current_weather else None,
                'forecast': [
                    {
                        'date': day.date.isoformat(),
                        'temp_min': day.temp_min,
                        'temp_max': day.temp_max,
                        'condition': day.conditions[0].description if day.conditions else None,
                        'humidity': day.humidity,
                        'rain_chance': day.pop * 100
                    }
                    for day in self.current_forecast
                ] if self.current_forecast else [],
                'favorites': self.favorites
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.display.print_success(f"All data exported to {filepath}")
            
        except IOError as e:
            self.display.print_error(f"Could not export data: {e}")
    
    def _refresh_data(self):
        """Refresh all weather data."""
        self.display.display_progress("Refreshing all data")
        
        # Clear cache for current city
        self.api.clear_cache()
        
        # Fetch new data
        success1 = self._update_current_weather()
        success2 = self._update_forecast()
        
        self.display.hide_progress()
        
        if success1 or success2:
            self.display.print_success("Data refreshed successfully")
        else:
            self.display.print_error("Failed to refresh data")
        
        input("\nPress Enter to continue...")
    
    def run(self):
        """Main application loop."""
        # Initial data fetch
        self._update_current_weather()
        self._update_forecast()
        
        while True:
            try:
                # Display main menu
                unit_char = 'C' if self.current_unit == 'metric' else 'F'
                self.display.display_menu(self.current_city, unit_char)
                
                # Get user input
                choice = input("Enter choice (1-9, 0 to exit): ").strip()
                
                if choice == '0':
                    # Exit
                    print("\nThank you for using Weather Dashboard! 👋")
                    break
                
                elif choice == '1':
                    # Search city
                    self._search_city()
                
                elif choice == '2':
                    # Current weather
                    self._display_current_weather()
                
                elif choice == '3':
                    # Forecast
                    self._display_forecast()
                
                elif choice == '4':
                    # Favorites
                    self._manage_favorites()
                
                elif choice == '5':
                    # Settings
                    self._manage_settings()
                
                elif choice == '6':
                    # Statistics
                    self._show_statistics()
                
                elif choice == '7':
                    # Refresh data
                    self._refresh_data()
                
                elif choice == '8':
                    # Export data
                    self._export_data()
                
                elif choice == '9':
                    # Help
                    self.display.display_help()
                    input("\nPress Enter to continue...")
                
                else:
                    # Quick commands
                    command = choice.lower()
                    
                    if command in ['c', 'f']:
                        # Toggle temperature unit
                        if command == 'c':
                            self.current_unit = 'metric'
                        else:
                            self.current_unit = 'imperial'
                        
                        self.settings['unit'] = self.current_unit
                        self._save_settings()
                        
                        # Refresh data with new unit
                        self._update_current_weather()
                        self._update_forecast()
                        
                        unit_name = 'Celsius' if self.current_unit == 'metric' else 'Fahrenheit'
                        self.display.print_success(f"Switched to {unit_name}")
                        input("\nPress Enter to continue...")
                    
                    elif command == 'clear':
                        self.display.clear_screen()
                    
                    elif command in ['quit', 'exit']:
                        print("\nGoodbye! 👋")
                        break
                    
                    elif command == 'help':
                        self.display.display_help()
                        input("\nPress Enter to continue...")
                    
                    else:
                        # Assume it's a city name
                        self.current_city = choice
                        self.current_country = None
                        
                        # Check if input includes country code
                        if ',' in choice:
                            parts = [p.strip() for p in choice.split(',')]
                            if len(parts) == 2:
                                self.current_city, self.current_country = parts
                        
                        self._update_current_weather()
                        self._update_forecast()
                        
                        if self.current_weather:
                            self.display.display_current_weather(self.current_weather)
                            input("\nPress Enter to continue...")
                        else:
                            self.display.print_error(f"Could not find weather for {choice}")
            
            except KeyboardInterrupt:
                print("\n\nInterrupted by user. Exiting...")
                break
            
            except Exception as e:
                self.display.print_error(f"Unexpected error: {e}")
                input("\nPress Enter to continue...")

def main():
    """Main entry point for the Weather Dashboard."""
    try:
        app = WeatherDashboard()
        app.run()
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        print("\nPlease check your configuration and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()