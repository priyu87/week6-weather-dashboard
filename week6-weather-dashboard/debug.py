#!/usr/bin/env python3
"""
Debug script for Weather Dashboard
"""

import os
import sys
import json
from pathlib import Path

print("🔧 DEBUGGING WEATHER DASHBOARD")
print("=" * 50)

# 1. Check current directory
print(f"Current directory: {os.getcwd()}")
print(f"Python version: {sys.version}")

# 2. Check if .env file exists and has API key
env_path = Path(".env")
if env_path.exists():
    print(f"\n✅ .env file found")
    with open(env_path, 'r') as f:
        content = f.read()
        if "OPENWEATHER_API_KEY" in content:
            print("✅ API key found in .env")
            # Extract the key
            for line in content.split('\n'):
                if 'OPENWEATHER_API_KEY' in line:
                    key_value = line.split('=')[1].strip()
                    if key_value and key_value != 'your_api_key_here':
                        print(f"✅ API Key: {key_value[:10]}... (length: {len(key_value)})")
                    else:
                        print("❌ API key not set properly in .env")
                        print("   Get a free key from: https://openweathermap.org/api")
        else:
            print("❌ OPENWEATHER_API_KEY not found in .env")
else:
    print("❌ .env file not found!")

# 3. Check installed packages
print(f"\n📦 Checking packages...")
try:
    import dotenv
    print("✅ python-dotenv is installed")
except ImportError:
    print("❌ python-dotenv is NOT installed")
    print("   Run: pip install python-dotenv")

try:
    import requests
    print("✅ requests is installed")
except ImportError:
    print("❌ requests is NOT installed")
    print("   Run: pip install requests")

# 4. Test API directly
print(f"\n🌐 Testing API connection...")
import requests

# Test with a simple API call
try:
    # Get your IP first
    response = requests.get("https://api.ipify.org?format=json", timeout=5)
    if response.status_code == 200:
        print(f"✅ Internet connection: OK")
    else:
        print(f"❌ Internet connection issue")
except Exception as e:
    print(f"❌ No internet connection: {e}")

# 5. Test OpenWeatherMap API directly
print(f"\n🌤️ Testing OpenWeatherMap API...")
api_key = os.getenv('OPENWEATHER_API_KEY', '')
if api_key and api_key != 'your_api_key_here':
    try:
        test_url = f"http://api.openweathermap.org/data/2.5/weather?q=London&appid={api_key}&units=metric"
        response = requests.get(test_url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API connection successful!")
            print(f"   City: {data.get('name')}")
            print(f"   Temp: {data.get('main', {}).get('temp')}°C")
            print(f"   Weather: {data.get('weather', [{}])[0].get('description')}")
        elif response.status_code == 401:
            print(f"❌ API Error 401: Invalid API key")
            print(f"   Your key: {api_key[:10]}...")
            print(f"   Get a valid key from: https://openweathermap.org/api")
        elif response.status_code == 429:
            print(f"❌ API Error 429: Rate limit exceeded")
        else:
            print(f"❌ API Error {response.status_code}: {response.text[:100]}")
    except Exception as e:
        print(f"❌ API test failed: {e}")
else:
    print(f"❌ API key not set or invalid")
    print(f"   Current key: {api_key}")

print(f"\n" + "=" * 50)
print(f"🚀 To run the app: python run_simple.py")
