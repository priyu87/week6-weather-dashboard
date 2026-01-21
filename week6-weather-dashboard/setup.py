#!/usr/bin/env python3
"""
Setup script for Weather Dashboard Application.
Run this once to create missing files and folders.
"""

import os
import json
from pathlib import Path

def setup_project():
    """Setup the project with missing files and folders."""
    
    print("🚀 Setting up Weather Dashboard Application...")
    
    # Create directories
    directories = [
        'data/cache',
        'data/exports',
        'tests'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    # Create __init__.py files
    init_files = [
        'weather_app/__init__.py',
        'tests/__init__.py'
    ]
    
    for init_file in init_files:
        if not Path(init_file).exists():
            Path(init_file).write_text('"""Package initialization."""\n')
            print(f"✓ Created: {init_file}")
    
    # Create data files
    data_files = {
        'data/favorites.json': [],
        'data/settings.json': {
            'unit': 'metric',
            'use_colors': True,
            'show_icons': True,
            'default_city': 'London',
            'cache_duration': 10
        }
    }
    
    for filepath, content in data_files.items():
        if not Path(filepath).exists():
            with open(filepath, 'w') as f:
                json.dump(content, f, indent=2)
            print(f"✓ Created: {filepath}")
    
    # Create .env file from .env.example if it exists
    if Path('.env.example').exists() and not Path('.env').exists():
        with open('.env.example', 'r') as src:
            with open('.env', 'w') as dst:
                dst.write(src.read())
        print("✓ Created .env file from template")
        print("⚠️  IMPORTANT: Edit .env file and add your OpenWeatherMap API key!")
    
    print("\n✅ Setup complete!")
    print("\n📋 Next steps:")
    print("1. Get a free API key from: https://openweathermap.org/api")
    print("2. Edit .env file and add: OPENWEATHER_API_KEY=your_key_here")
    print("3. Install dependencies: pip install -r requirements.txt")
    print("4. Run the app: python -m weather_app.main")
    print("\n🚀 Enjoy your Weather Dashboard!")

if __name__ == "__main__":
    setup_project()