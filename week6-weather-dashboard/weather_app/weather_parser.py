"""
Weather data parsing module.
Processes API responses into usable data structures.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

from .config import Config

class TemperatureUnit(Enum):
    """Temperature unit enumeration."""
    CELSIUS = "celsius"
    FAHRENHEIT = "fahrenheit"
    KELVIN = "kelvin"

@dataclass
class WeatherCondition:
    """Dataclass for weather conditions."""
    main: str
    description: str
    icon: str
    
    def get_icon(self) -> str:
        """Get weather icon based on condition."""
        if not Config.SHOW_ICONS:
            return ''
        
        condition_lower = self.main.lower()
        for key, icon in Config.WEATHER_ICONS.items():
            if key in condition_lower:
                return icon
        return '☀️'  # Default icon
    
    def __str__(self) -> str:
        icon = self.get_icon()
        return f"{icon} {self.description.capitalize()}"

@dataclass
class CurrentWeather:
    """Dataclass for current weather data."""
    location: str
    country: str
    temperature: float
    feels_like: float
    humidity: int
    pressure: int
    wind_speed: float
    wind_direction: int
    visibility: int
    clouds: int
    sunrise: datetime
    sunset: datetime
    conditions: List[WeatherCondition]
    timestamp: datetime
    unit: TemperatureUnit
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'location': self.location,
            'country': self.country,
            'temperature': self.temperature,
            'feels_like': self.feels_like,
            'humidity': self.humidity,
            'pressure': self.pressure,
            'wind_speed': self.wind_speed,
            'wind_direction': self.wind_direction,
            'visibility': self.visibility,
            'clouds': self.clouds,
            'sunrise': self.sunrise.isoformat(),
            'sunset': self.sunset.isoformat(),
            'conditions': [c.__dict__ for c in self.conditions],
            'timestamp': self.timestamp.isoformat(),
            'unit': self.unit.value
        }
    
    @classmethod
    def from_openweather(cls, data: Dict, unit: TemperatureUnit = TemperatureUnit.CELSIUS) -> 'CurrentWeather':
        """Create from OpenWeatherMap API response."""
        return cls(
            location=data['name'],
            country=data['sys']['country'],
            temperature=data['main']['temp'],
            feels_like=data['main']['feels_like'],
            humidity=data['main']['humidity'],
            pressure=data['main']['pressure'],
            wind_speed=data['wind']['speed'],
            wind_direction=data['wind'].get('deg', 0),
            visibility=data.get('visibility', 10000) / 1000,  # Convert to km
            clouds=data['clouds']['all'],
            sunrise=datetime.fromtimestamp(data['sys']['sunrise']),
            sunset=datetime.fromtimestamp(data['sys']['sunset']),
            conditions=[
                WeatherCondition(
                    main=cond['main'],
                    description=cond['description'],
                    icon=cond['icon']
                )
                for cond in data['weather']
            ],
            timestamp=datetime.fromtimestamp(data['dt']),
            unit=unit
        )

@dataclass
class ForecastDay:
    """Dataclass for daily forecast."""
    date: datetime
    temp_min: float
    temp_max: float
    temp_day: float
    temp_night: float
    humidity: int
    pressure: int
    wind_speed: float
    conditions: List[WeatherCondition]
    pop: float  # Probability of precipitation
    
    def get_formatted_date(self) -> str:
        """Get formatted date string."""
        return self.date.strftime("%a %d %b")
    
    def __str__(self) -> str:
        icon = self.conditions[0].get_icon() if self.conditions else '☀️'
        return f"{self.get_formatted_date()}: {icon} {self.temp_min:.0f}°C / {self.temp_max:.0f}°C"

class WeatherParser:
    """Parser for weather API responses."""
    
    @staticmethod
    def parse_current_weather(data: Dict, unit: str = 'metric') -> Optional[CurrentWeather]:
        """Parse current weather data from API response."""
        if not data or 'main' not in data:
            return None
        
        try:
            # Determine temperature unit
            if unit == 'imperial':
                temp_unit = TemperatureUnit.FAHRENHEIT
            elif unit == 'standard':
                temp_unit = TemperatureUnit.KELVIN
            else:
                temp_unit = TemperatureUnit.CELSIUS
            
            return CurrentWeather.from_openweather(data, temp_unit)
        except (KeyError, TypeError) as e:
            print(f"Error parsing weather data: {e}")
            return None
    
    @staticmethod
    def parse_forecast(data: Dict, unit: str = 'metric') -> List[ForecastDay]:
        """Parse 5-day forecast data."""
        if not data or 'list' not in data:
            return []
        
        try:
            # Group by day
            daily_data = {}
            for forecast in data['list']:
                date = datetime.fromtimestamp(forecast['dt']).date()
                if date not in daily_data:
                    daily_data[date] = {
                        'temps': [],
                        'humidity': [],
                        'pressure': [],
                        'wind_speed': [],
                        'conditions': [],
                        'pop': []
                    }
                
                daily_data[date]['temps'].append(forecast['main']['temp'])
                daily_data[date]['humidity'].append(forecast['main']['humidity'])
                daily_data[date]['pressure'].append(forecast['main']['pressure'])
                daily_data[date]['wind_speed'].append(forecast['wind']['speed'])
                daily_data[date]['conditions'].append(forecast['weather'][0])
                daily_data[date]['pop'].append(forecast.get('pop', 0))
            
            # Create ForecastDay objects
            forecast_days = []
            for date, values in list(daily_data.items())[:5]:  # Limit to 5 days
                # Get main condition (most frequent)
                main_condition = max(
                    set(values['conditions']),
                    key=lambda x: values['conditions'].count(x)
                )
                
                forecast_days.append(ForecastDay(
                    date=datetime.combine(date, datetime.min.time()),
                    temp_min=min(values['temps']),
                    temp_max=max(values['temps']),
                    temp_day=max(values['temps'][:4]),  # Daytime temps
                    temp_night=min(values['temps'][-4:]),  # Nighttime temps
                    humidity=sum(values['humidity']) // len(values['humidity']),
                    pressure=sum(values['pressure']) // len(values['pressure']),
                    wind_speed=sum(values['wind_speed']) / len(values['wind_speed']),
                    conditions=[
                        WeatherCondition(
                            main=main_condition['main'],
                            description=main_condition['description'],
                            icon=main_condition['icon']
                        )
                    ],
                    pop=max(values['pop'])
                ))
            
            return forecast_days
            
        except (KeyError, TypeError) as e:
            print(f"Error parsing forecast data: {e}")
            return []
    
    @staticmethod
    def parse_location_search(data: List[Dict]) -> List[Dict]:
        """Parse city search results."""
        if not data:
            return []
        
        locations = []
        for item in data[:5]:  # Limit to 5 results
            location = {
                'name': item['name'],
                'country': item['country'],
                'state': item.get('state', ''),
                'coordinates': f"{item['lat']}, {item['lon']}"
            }
            locations.append(location)
        
        return locations
    
    @staticmethod
    def convert_temperature(temp: float, from_unit: str, to_unit: str) -> float:
        """Convert temperature between units."""
        # Convert to Celsius first
        if from_unit == 'fahrenheit':
            temp_c = (temp - 32) * 5/9
        elif from_unit == 'kelvin':
            temp_c = temp - 273.15
        else:  # celsius
            temp_c = temp
        
        # Convert to target unit
        if to_unit == 'fahrenheit':
            return (temp_c * 9/5) + 32
        elif to_unit == 'kelvin':
            return temp_c + 273.15
        else:  # celsius
            return temp_c
    
    @staticmethod
    def convert_speed(speed: float, from_unit: str, to_unit: str) -> float:
        """Convert speed between units."""
        # km/h to m/s: divide by 3.6
        # m/s to mph: multiply by 2.237
        # km/h to mph: divide by 1.609
        
        if from_unit == 'km/h' and to_unit == 'm/s':
            return speed / 3.6
        elif from_unit == 'm/s' and to_unit == 'km/h':
            return speed * 3.6
        elif from_unit == 'mph' and to_unit == 'km/h':
            return speed * 1.609
        elif from_unit == 'km/h' and to_unit == 'mph':
            return speed / 1.609
        else:
            return speed
    
    @staticmethod
    def get_wind_direction(degrees: int) -> str:
        """Convert wind degrees to direction."""
        directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                     'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
        index = round(degrees / 22.5) % 16
        return directions[index]
    
    @staticmethod
    def get_uv_index_level(uv: float) -> Tuple[str, str]:
        """Get UV index level and recommendation."""
        if uv <= 2:
            return "Low", "No protection required"
        elif uv <= 5:
            return "Moderate", "Protection recommended"
        elif uv <= 7:
            return "High", "Protection essential"
        elif uv <= 10:
            return "Very High", "Extra protection needed"
        else:
            return "Extreme", "Avoid sun exposure"
    
    @staticmethod
    def get_air_quality_level(aqi: int) -> Tuple[str, str]:
        """Get air quality level and description."""
        levels = {
            1: ("Good", "Air quality is satisfactory"),
            2: ("Fair", "Air quality is acceptable"),
            3: ("Moderate", "Sensitive groups should limit outdoor activity"),
            4: ("Poor", "Health effects possible for everyone"),
            5: ("Very Poor", "Health alert: everyone may experience effects")
        }
        return levels.get(aqi, ("Unknown", "No data available"))