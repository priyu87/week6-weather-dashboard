"""
Weather display module.
Handles all output formatting and user interface display.
"""

import os
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import json

from .config import Config
from .weather_parser import CurrentWeather, ForecastDay, WeatherParser

class WeatherDisplay:
    """Handles display of weather information."""
    
    @staticmethod
    def clear_screen():
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    @staticmethod
    def print_header(title: str, width: int = 60):
        """Print a formatted header."""
        print("\n" + "=" * width)
        print(f"{title:^{width}}")
        print("=" * width)
    
    @staticmethod
    def print_subheader(title: str, width: int = 60):
        """Print a formatted subheader."""
        print("\n" + "-" * width)
        print(f"{title}")
        print("-" * width)
    
    @staticmethod
    def print_success(message: str):
        """Print a success message."""
        if Config.USE_COLORS:
            print(f"\033[92m✓ {message}\033[0m")
        else:
            print(f"✓ {message}")
    
    @staticmethod
    def print_error(message: str):
        """Print an error message."""
        if Config.USE_COLORS:
            print(f"\033[91m✗ {message}\033[0m")
        else:
            print(f"✗ {message}")
    
    @staticmethod
    def print_warning(message: str):
        """Print a warning message."""
        if Config.USE_COLORS:
            print(f"\033[93m⚠️  {message}\033[0m")
        else:
            print(f"⚠️  {message}")
    
    @staticmethod
    def print_info(message: str):
        """Print an info message."""
        if Config.USE_COLORS:
            print(f"\033[94mℹ️  {message}\033[0m")
        else:
            print(f"ℹ️  {message}")
    
    @staticmethod
    def display_current_weather(weather: CurrentWeather, show_details: bool = True):
        """Display current weather information."""
        if not weather:
            WeatherDisplay.print_error("No weather data available")
            return
        
        # Get temperature with color
        temp_color = Config.get_temp_color(weather.temperature)
        temp_str = f"{temp_color}{weather.temperature:.1f}°{weather.unit.value[0].upper()}{Config.reset_color()}"
        feels_like_str = f"{weather.feels_like:.1f}°{weather.unit.value[0].upper()}"
        
        # Get conditions with icons
        conditions = " ".join(str(cond) for cond in weather.conditions)
        
        # Wind direction
        wind_dir = WeatherParser.get_wind_direction(weather.wind_direction)
        
        # Location and time
        location = f"{weather.location}, {weather.country}"
        update_time = weather.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        
        # Display header
        WeatherDisplay.print_header("🌤️ CURRENT WEATHER", 60)
        
        # Location and time
        print(f"\n📍 Location: {location}")
        print(f"🕐 Updated: {update_time}")
        
        # Main weather info
        print(f"\n{conditions}")
        print(f"🌡️  Temperature: {temp_str} (Feels like: {feels_like_str})")
        
        if show_details:
            # Detailed information
            print(f"\n📊 Details:")
            print(f"   💧 Humidity: {weather.humidity}%")
            print(f"   🎈 Pressure: {weather.pressure} hPa")
            print(f"   💨 Wind: {weather.wind_speed:.1f} km/h from {wind_dir}")
            print(f"   👁️  Visibility: {weather.visibility:.1f} km")
            print(f"   ☁️  Clouds: {weather.clouds}%")
            print(f"   🌅 Sunrise: {weather.sunrise.strftime('%H:%M')}")
            print(f"   🌇 Sunset: {weather.sunset.strftime('%H:%M')}")
    
    @staticmethod
    def display_forecast(forecast_days: List[ForecastDay], unit: str = 'celsius'):
        """Display weather forecast."""
        if not forecast_days:
            WeatherDisplay.print_warning("No forecast data available")
            return
        
        WeatherDisplay.print_header("📅 5-DAY FORECAST", 60)
        
        print("\nDay         Weather        Temperature    Rain   Wind")
        print("-" * 60)
        
        for day in forecast_days:
            # Format date
            date_str = day.get_formatted_date()
            
            # Weather icon and description
            condition_icon = day.conditions[0].get_icon() if day.conditions else "☀️"
            condition_desc = day.conditions[0].description.capitalize() if day.conditions else "Clear"
            
            # Temperature with colors
            temp_color_min = Config.get_temp_color(day.temp_min)
            temp_color_max = Config.get_temp_color(day.temp_max)
            
            if unit == 'fahrenheit':
                temp_min = (day.temp_min * 9/5) + 32
                temp_max = (day.temp_max * 9/5) + 32
                temp_unit = "°F"
            else:
                temp_min = day.temp_min
                temp_max = day.temp_max
                temp_unit = "°C"
            
            temp_str = f"{temp_color_min}{temp_min:.0f}{temp_unit}{Config.reset_color()}/{temp_color_max}{temp_max:.0f}{temp_unit}{Config.reset_color()}"
            
            # Rain probability
            rain_prob = day.pop * 100
            rain_str = f"{rain_prob:.0f}%" if rain_prob > 0 else "0%"
            
            # Wind speed
            wind_str = f"{day.wind_speed:.1f} km/h"
            
            # Print forecast line
            print(f"{date_str:12} {condition_icon:3} {condition_desc:15} {temp_str:16} {rain_str:6} {wind_str:8}")
        
        print()
    
    @staticmethod
    def display_search_results(results: List[Dict]):
        """Display city search results."""
        if not results:
            WeatherDisplay.print_info("No matching cities found")
            return
        
        WeatherDisplay.print_subheader("📍 SEARCH RESULTS")
        
        for i, location in enumerate(results, 1):
            state_str = f", {location['state']}" if location['state'] else ""
            print(f"{i}. {location['name']}{state_str}, {location['country']}")
            print(f"   Coordinates: {location['coordinates']}")
        
        print()
    
    @staticmethod
    def display_favorites(favorites: List[Dict]):
        """Display favorite cities."""
        if not favorites:
            WeatherDisplay.print_info("No favorite cities saved")
            return
        
        WeatherDisplay.print_subheader("⭐ FAVORITE CITIES")
        
        for i, fav in enumerate(favorites, 1):
            last_viewed = fav.get('last_viewed', 'Never')
            print(f"{i}. {fav['city']}, {fav['country']}")
            if last_viewed != 'Never':
                print(f"   Last viewed: {last_viewed}")
        print()
    
    @staticmethod
    def display_statistics(api_stats: Dict, cache_stats: Dict):
        """Display API and cache statistics."""
        WeatherDisplay.print_header("📊 STATISTICS")
        
        print("\nAPI Usage:")
        print(f"  • OpenWeatherMap API: {'Available' if api_stats.get('openweather') else 'Not configured'}")
        print(f"  • WeatherAPI: {'Available' if api_stats.get('weatherapi') else 'Not configured'}")
        print(f"  • Cache enabled: {api_stats.get('cache_enabled', True)}")
        
        print("\nCache Information:")
        print(f"  • Cached files: {cache_stats.get('files', 0)}")
        print(f"  • Cache size: {cache_stats.get('size_mb', 0):.2f} MB")
        print(f"  • Cache directory: {cache_stats.get('cache_dir', 'Not set')}")
        
        print()
    
    @staticmethod
    def display_weather_alerts(alerts: List[Dict]):
        """Display weather alerts and warnings."""
        if not alerts:
            return
        
        WeatherDisplay.print_header("⚠️ WEATHER ALERTS", 60)
        
        for alert in alerts:
            print(f"\n🔴 {alert.get('event', 'Alert')}")
            print(f"   From: {alert.get('start', 'Unknown')}")
            print(f"   To: {alert.get('end', 'Unknown')}")
            print(f"   Severity: {alert.get('severity', 'Unknown')}")
            print(f"   Description: {alert.get('description', 'No description')}")
        
        print()
    
    @staticmethod
    def display_air_quality(aqi_data: Dict):
        """Display air quality information."""
        if not aqi_data:
            return
        
        aqi = aqi_data.get('us-epa-index', 1)
        level, description = WeatherParser.get_air_quality_level(aqi)
        
        WeatherDisplay.print_subheader("🌫️ AIR QUALITY")
        
        # Color code based on AQI
        if Config.USE_COLORS:
            if aqi <= 2:
                color = '\033[92m'  # Green
            elif aqi <= 3:
                color = '\033[93m'  # Yellow
            else:
                color = '\033[91m'  # Red
            print(f"{color}Air Quality Index (US): {aqi} - {level}\033[0m")
        else:
            print(f"Air Quality Index (US): {aqi} - {level}")
        
        print(f"Status: {description}")
        
        # Display pollutants if available
        if 'co' in aqi_data:
            print("\nPollutants:")
            print(f"  • CO: {aqi_data['co']:.1f} μg/m³")
            print(f"  • NO₂: {aqi_data['no2']:.1f} μg/m³")
            print(f"  • O₃: {aqi_data['o3']:.1f} μg/m³")
            print(f"  • SO₂: {aqi_data['so2']:.1f} μg/m³")
            print(f"  • PM2.5: {aqi_data['pm2_5']:.1f} μg/m³")
            print(f"  • PM10: {aqi_data['pm10']:.1f} μg/m³")
        
        print()
    
    @staticmethod
    def display_historical_comparison(historical_data: List[Dict]):
        """Display historical weather comparison."""
        if not historical_data:
            return
        
        WeatherDisplay.print_header("📈 HISTORICAL COMPARISON")
        
        print("\nDate         Temp (°C)  Condition")
        print("-" * 40)
        
        for data in historical_data:
            date = data.get('date', 'Unknown')
            temp = data.get('temp', 'N/A')
            condition = data.get('condition', 'Unknown')
            
            print(f"{date:12} {temp:10}  {condition}")
        
        print()
    
    @staticmethod
    def display_menu(current_city: str = None, unit: str = 'C'):
        """Display the main menu."""
        WeatherDisplay.clear_screen()
        
        # ASCII Art Header
        print("""
╔══════════════════════════════════════════╗
║         🌤️ WEATHER DASHBOARD 🌤️         ║
╚══════════════════════════════════════════╝
        """)
        
        # Current status
        if current_city:
            print(f"📍 Current Location: {current_city}")
            print(f"🌡️  Temperature Unit: °{unit}")
            print()
        
        # Menu options
        print("📋 MAIN MENU:")
        print(" 1. 🔍 Search City")
        print(" 2. 📍 Current Weather")
        print(" 3. 📅 5-Day Forecast")
        print(" 4. ⭐ Favorites")
        print(" 5. ⚙️  Settings")
        print(" 6. 📊 Statistics")
        print(" 7. 🔄 Refresh Data")
        print(" 8. 💾 Export Data")
        print(" 9. ❓ Help")
        print(" 0. 🚪 Exit")
        print()
    
    @staticmethod
    def display_settings(current_settings: Dict):
        """Display settings menu."""
        WeatherDisplay.print_header("⚙️ SETTINGS")
        
        print("\nCurrent Settings:")
        print(f" 1. Temperature Unit: {current_settings.get('unit', 'Celsius')}")
        print(f" 2. Use Colors: {'Yes' if current_settings.get('use_colors', True) else 'No'}")
        print(f" 3. Show Icons: {'Yes' if current_settings.get('show_icons', True) else 'No'}")
        print(f" 4. Default City: {current_settings.get('default_city', 'London')}")
        print(f" 5. Cache Duration: {current_settings.get('cache_duration', 10)} minutes")
        print()
        print("Type the number to change setting or 'back' to return:")
    
    @staticmethod
    def display_help():
        """Display help information."""
        WeatherDisplay.print_header("❓ HELP")
        
        print("""
Commands:
• Type city name to search: 'London', 'New York', 'Tokyo'
• Use 'favorites' to view saved cities
• Use 'settings' to change display options
• Use 'refresh' to update current weather
• Use 'export' to save data to CSV
• Use 'clear' to clear screen
• Use 'quit' or 'exit' to close

Weather Icons:
☀️  Clear      🌤️  Few Clouds   ⛅  Partly Cloudy
☁️  Cloudy     🌧️  Rain        🌦️  Drizzle
⛈️  Thunder    ❄️  Snow        🌫️  Fog/Mist

Temperature Colors:
🟦 Blue: Below 0°C    🟩 Green: 10-20°C
🟨 Yellow: 20-30°C    🟥 Red: Above 30°C

Tips:
• Add country code for better search: 'Paris, FR'
• Use 'c' or 'f' to toggle temperature units
• Cache reduces API calls (10 min default)
• Save favorite cities for quick access
        """)
    
    @staticmethod
    def display_export_options():
        """Display export options."""
        WeatherDisplay.print_subheader("💾 EXPORT DATA")
        
        print("Export options:")
        print("1. Current weather to CSV")
        print("2. Forecast to CSV")
        print("3. All data to JSON")
        print("4. Back to menu")
        print("\nChoose option (1-4):")
    
    @staticmethod
    def display_progress(message: str):
        """Display progress message."""
        if Config.USE_COLORS:
            print(f"\033[94m⏳ {message}...\033[0m", end='', flush=True)
        else:
            print(f"⏳ {message}...", end='', flush=True)
    
    @staticmethod
    def hide_progress():
        """Clear progress message."""
        print('\r' + ' ' * 50 + '\r', end='', flush=True)