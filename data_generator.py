"""
Generador de datos meteorológicos para ciudades de Estados Unidos.
Este script crea el archivo CSV con datos realistas de temperatura y humedad.
"""

import csv
import random
from datetime import datetime

# Ciudades principales de Estados Unidos con sus estados
US_CITIES = [
    ("New York", "NY", 40.7128, -74.0060),
    ("Los Angeles", "CA", 34.0522, -118.2437),
    ("Chicago", "IL", 41.8781, -87.6298),
    ("Houston", "TX", 29.7604, -95.3698),
    ("Phoenix", "AZ", 33.4484, -112.0740),
    ("Philadelphia", "PA", 39.9526, -75.1652),
    ("San Antonio", "TX", 29.4241, -98.4936),
    ("San Diego", "CA", 32.7157, -117.1611),
    ("Dallas", "TX", 32.7767, -96.7970),
    ("San Jose", "CA", 37.3382, -121.8863),
    ("Austin", "TX", 30.2672, -97.7431),
    ("Jacksonville", "FL", 30.3322, -81.6557),
    ("Fort Worth", "TX", 32.7555, -97.3308),
    ("Columbus", "OH", 39.9612, -82.9988),
    ("Charlotte", "NC", 35.2271, -80.8431),
    ("Seattle", "WA", 47.6062, -122.3321),
    ("Denver", "CO", 39.7392, -104.9903),
    ("Boston", "MA", 42.3601, -71.0589),
    ("Nashville", "TN", 36.1627, -86.7816),
    ("Detroit", "MI", 42.3314, -83.0458),
    ("Miami", "FL", 25.7617, -80.1918),
    ("Atlanta", "GA", 33.7490, -84.3880),
    ("Portland", "OR", 45.5152, -122.6784),
    ("Sacramento", "CA", 38.5816, -121.4944),
    ("Las Vegas", "NV", 36.1699, -115.1398),
    ("Kansas City", "MO", 39.0997, -94.5786),
    ("Tampa", "FL", 27.9506, -82.4572),
    ("Orlando", "FL", 28.5383, -81.3792),
    ("Minneapolis", "MN", 44.9778, -93.2650),
    ("Cleveland", "OH", 41.4993, -81.6944),
    ("Riverside", "CA", 33.9533, -117.3961),
    ("St. Louis", "MO", 38.6270, -90.1994),
    ("Baltimore", "MD", 39.2904, -76.6122),
    ("Pittsburgh", "PA", 40.4406, -79.9959),
    ("Newark", "NJ", 40.7357, -74.1724),
    ("Buffalo", "NY", 42.8864, -78.8784),
    ("Milwaukee", "WI", 43.0389, -87.9065),
    ("Cincinnati", "OH", 39.1031, -84.5120),
    ("Henderson", "NV", 36.0312, -114.9817),
    ("Indianapolis", "IN", 39.7684, -86.1581),
    ("Scottsdale", "AZ", 33.4942, -111.9261),
    ("Jackson", "MS", 32.2988, -90.1848),
    ("Richmond", "VA", 37.5407, -77.4360),
    ("Louisville", "KY", 38.2527, -85.7585),
    ("Oakland", "CA", 37.8044, -122.2712),
    ("Memphis", "TN", 35.1495, -90.0490),
    ("Salt Lake City", "UT", 40.7608, -111.8910),
    ("Raleigh", "NC", 35.7796, -78.6382),
    ("Colorado Springs", "CO", 38.8339, -104.8214),
    ("Tucson", "AZ", 32.2226, -110.9747),
    ("Honolulu", "HI", 21.3069, -157.8583),
    ("Virginia Beach", "VA", 36.8529, -75.9780),
    ("Oakland", "CA", 37.8044, -122.2712),
    ("Santa Ana", "CA", 33.7455, -117.8677),
    ("Fresno", "CA", 36.7378, -119.7871),
    ("Mesa", "AZ", 33.4152, -111.8315),
    ("Long Beach", "CA", 33.7701, -118.1937),
    ("Birmingham", "AL", 33.5207, -86.8025),
    ("Omaha", "NE", 41.2565, -95.9345),
    ("Rochester", "NY", 43.1566, -77.6088),
    ("Providence", "RI", 41.8240, -71.4128),
    ("Tulsa", "OK", 36.1540, -95.9928),
    ("Oklahoma City", "OK", 35.4676, -97.5164),
    ("Wichita", "KS", 37.6889, -97.3361),
    ("Fayetteville", "AR", 36.0626, -94.1574),
    ("Albuquerque", "NM", 35.0844, -106.6504),
    ("Baton Rouge", "LA", 30.4515, -91.1871),
    ("Akron", "OH", 41.0814, -81.5190),
    ("Ann Arbor", "MI", 42.2808, -83.7430),
    ("Boise", "ID", 43.6150, -116.2023),
    ("Madison", "WI", 43.0731, -89.4012),
    ("Charleston", "SC", 32.7765, -79.9311),
    ("Bakersfield", "CA", 35.3733, -119.0187),
    ("Knoxville", "TN", 35.9606, -83.9207),
    ("Springfield", "MO", 37.2089, -93.2923),
    ("Columbia", "SC", 34.0007, -81.0348),
    ("Fort Lauderdale", "FL", 26.1224, -80.1431),
    ("Shreveport", "LA", 32.5252, -93.7502),
    ("New Orleans", "LA", 29.9511, -90.0715),
    ("Winston-Salem", "NC", 36.0999, -80.2444),
    ("Tallahassee", "FL", 30.4383, -84.2807),
    ("El Paso", "TX", 31.7619, -106.4850),
    ("Syracuse", "NY", 43.0481, -76.1474),
    ("Des Moines", "IA", 41.5868, -93.6250),
    ("Gulfport", "MS", 30.3674, -89.0928),
    ("Spokane", "WA", 47.6589, -117.4390),
    ("Aurora", "IL", 41.7606, -88.3201),
    ("Chattanooga", "TN", 35.0456, -85.3097),
    ("Fort Wayne", "IN", 41.0793, -85.1391),
    ("Sarasota", "FL", 27.3364, -82.5307),
    ("Lubbock", "TX", 33.5779, -101.8552),
    ("St. Petersburg", "FL", 27.7731, -82.6400),
    ("Glendale", "AZ", 33.5387, -112.1854),
    ("Huntsville", "AL", 34.7304, -86.5861),
    ("Pensacola", "FL", 30.4213, -87.2169),
    ("Naples", "FL", 26.1420, -81.7958),
    ("Lancaster", "PA", 40.0379, -76.3055),
    ("Corpus Christi", "TX", 27.8006, -97.3964),
    ("Lansing", "MI", 42.7325, -84.5555),
    ("Visalia", "CA", 36.3302, -119.2921),
    ("温哥华", "BC", 49.2827, -123.1207),  # Vancouver (ciudad border)
]

# Descripciones climáticas basadas en región y temperatura
WEATHER_DESCRIPTIONS = {
    "sunny": ["Clear sky", "Sunny", "Mostly sunny", "Fair weather"],
    "cloudy": ["Cloudy", "Overcast", "Partly cloudy", "Mostly cloudy"],
    "rainy": ["Light rain", "Rainy", "Drizzle", "Showers"],
    "snow": ["Light snow", "Snow flurries", "Snow showers"],
    "storm": ["Thunderstorms", "Isolated thunderstorms", "Scattered storms"]
}

def get_base_temperature(lat, lon, month=12):
    """Calcula una temperatura base basada en latitud y mes (diciembre 2025)."""
    # Latitud base para temperatura (ecuador = caliente)
    abs_lat = abs(lat)
    
    # Temperatura base en Fahrenheit para diciembre
    if abs_lat < 25:  # Hawaii y sur de Florida
        base = 78
    elif abs_lat < 30:  # Texas, Florida costero, Arizona
        base = 65
    elif abs_lat < 35:  # California, Georgia, Louisiana, Mississippi
        base = 58
    elif abs_lat < 40:  # Tennessee, Alabama, Arizona norte, Nevada
        base = 48
    elif abs_lat < 42:  # Kansas, Missouri, Kentucky, Virginia
        base = 42
    elif abs_lat < 45:  # Illinois, Ohio, Pennsylvania, Nueva York
        base = 38
    else:  # Minnesota, Wisconsin, Michigan, Washington
        base = 32
    
    # Ajuste por mes (diciembre = invierno)
    base -= 15
    
    return base

def get_weather_description(temp_f, humidity, region):
    """Genera una descripción del clima basada en temperatura y humedad."""
    if temp_f >= 80:
        return random.choice(WEATHER_DESCRIPTIONS["sunny"])
    elif temp_f >= 65:
        if humidity > 70:
            return random.choice(WEATHER_DESCRIPTIONS["rainy"])
        else:
            return random.choice(WEATHER_DESCRIPTIONS["sunny"])
    elif temp_f >= 50:
        if humidity > 75:
            return random.choice(WEATHER_DESCRIPTIONS["cloudy"])
        else:
            return random.choice(WEATHER_DESCRIPTIONS["sunny"])
    elif temp_f >= 35:
        if humidity > 80:
            return random.choice(WEATHER_DESCRIPTIONS["snow"])
        else:
            return random.choice(WEATHER_DESCRIPTIONS["cloudy"])
    else:
        return random.choice(WEATHER_DESCRIPTIONS["snow"])

def generate_weather_data():
    """Genera datos meteorológicos para todas las ciudades."""
    data = []
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    for city, state, lat, lon in US_CITIES:
        base_temp = get_base_temperature(lat, lon)
        
        # Variación aleatoria de temperatura (±10°F)
        temp_f = round(base_temp + random.uniform(-8, 8), 1)
        
        # Humedad basada en región y temperatura
        if temp_f >= 75:
            humidity = random.randint(50, 85)
        elif temp_f >= 55:
            humidity = random.randint(40, 70)
        elif temp_f >= 40:
            humidity = random.randint(50, 75)
        else:
            humidity = random.randint(60, 85)
        
        # Determinar región para descripción
        if lat < 30:
            region = "south"
        elif lat < 38:
            region = "central"
        else:
            region = "north"
        
        description = get_weather_description(temp_f, humidity, region)
        
        data.append({
            "city": city,
            "state": state,
            "temperature_f": temp_f,
            "temperature_c": round((temp_f - 32) * 5/9, 1),
            "humidity_percent": humidity,
            "description": description,
            "latitude": lat,
            "longitude": lon,
            "last_updated": current_time
        })
    
    return data

def save_to_csv(data, filename="weather_data.csv"):
    """Guarda los datos en un archivo CSV."""
    fieldnames = [
        "city", "state", "temperature_f", "temperature_c", 
        "humidity_percent", "description", "latitude", "longitude", "last_updated"
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"✓ Archivo '{filename}' creado exitosamente con {len(data)} ciudades.")
    return filename

def main():
    print("=" * 60)
    print("GENERADOR DE DATOS METEOROLÓGICOS - EE.UU.")
    print("=" * 60)
    print(f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # Generar datos
    weather_data = generate_weather_data()
    
    # Guardar a CSV
    csv_file = save_to_csv(weather_data)
    
    # Mostrar algunos ejemplos
    print("\n📊 Muestra de datos generados:")
    print("-" * 60)
    for city_data in weather_data[:5]:
        print(f"  {city_data['city']}, {city_data['state']}: "
              f"{city_data['temperature_f']}°F ({city_data['temperature_c']}°C), "
              f"Humedad: {city_data['humidity_percent']}%, "
              f"{city_data['description']}")
    
    print("\n" + "=" * 60)
    print("Proceso completado exitosamente.")
    print("=" * 60)

if __name__ == "__main__":
    main()
