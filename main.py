"""
API FastAPI para datos meteorológicos de ciudades de Estados Unidos.
Esta API proporciona endpoints para consultar temperatura y humedad de ciudades estadounidenses.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
import uvicorn
import os

# Inicializar la aplicación FastAPI
app = FastAPI(
    title="API de Datos Meteorológicos de EE.UU.",
    description="API para consultar temperatura y humedad de ciudades estadounidenses desde archivo CSV",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS para permitir conexiones desde cualquier origen
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Variable global para almacenar los datos
df_weather = None

def load_weather_data():
    """Carga los datos meteorológicos desde el archivo CSV."""
    global df_weather
    
    csv_path = os.path.join(os.path.dirname(__file__), "weather_data.csv")
    
    try:
        df_weather = pd.read_csv(csv_path)
        # Convertir nombres de ciudades a minúsculas para búsqueda case-insensitive
        df_weather['city_lower'] = df_weather['city'].str.lower()
        print(f"✓ Datos cargados: {len(df_weather)} ciudades disponibles")
        return True
    except FileNotFoundError:
        print(f"✗ Error: No se encontró el archivo {csv_path}")
        return False
    except Exception as e:
        print(f"✗ Error al cargar datos: {str(e)}")
        return False

# Modelos Pydantic para respuestas
class WeatherInfo(BaseModel):
    city: str
    state: str
    temperature_f: float
    temperature_c: float
    humidity_percent: int
    description: str
    found: bool = True

class CityList(BaseModel):
    cities: List[str]
    total: int

class HealthResponse(BaseModel):
    status: str
    source: str
    cities_count: int
    timestamp: str

class ErrorResponse(BaseModel):
    error: str
    found: bool = False

@app.on_event("startup")
async def startup_event():
    """Evento de inicio para cargar datos."""
    print("\n" + "=" * 50)
    print("INICIANDO API METEOROLÓGICA DE EE.UU.")
    print("=" * 50)
    if load_weather_data():
        print("✓ API lista para recibir solicitudes")
    else:
        print("✗ Error al cargar datos meteorológicos")
    print("=" * 50 + "\n")

@app.get("/", response_model=HealthResponse)
async def health_check():
    """
    Endpoint de verificación de estado.
    Devuelve el estado de la API y estadísticas básicas.
    """
    return HealthResponse(
        status="online",
        source="csv_weather_service",
        cities_count=len(df_weather) if df_weather is not None else 0,
        timestamp=pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
    )

@app.get("/search/{city_name}", response_model=WeatherInfo)
async def search_city(city_name: str):
    """
    Busca los datos meteorológicos de una ciudad específica.
    
    - **city_name**: Nombre de la ciudad a buscar (case-insensitive)
    
    Devuelve los datos de temperatura, humedad y descripción climática.
    """
    if df_weather is None:
        raise HTTPException(status_code=503, detail="Datos meteorológicos no disponibles")
    
    city_lower = city_name.lower().strip()
    
    # Buscar ciudad
    result = df_weather[df_weather['city_lower'] == city_lower]
    
    if result.empty:
        # Buscar coincidencias parciales
        partial_match = df_weather[df_weather['city_lower'].str.contains(city_lower, na=False)]
        
        if not partial_match.empty:
            # Devolver la primera coincidencia parcial
            row = partial_match.iloc[0]
            return WeatherInfo(
                city=row['city'],
                state=row['state'],
                temperature_f=row['temperature_f'],
                temperature_c=row['temperature_c'],
                humidity_percent=row['humidity_percent'],
                description=row['description'],
                found=True
            )
        
        # Ciudad no encontrada
        raise HTTPException(
            status_code=404, 
            detail=f"Ciudad '{city_name}' no encontrada en la base de datos local"
        )
    
    row = result.iloc[0]
    return WeatherInfo(
        city=row['city'],
        state=row['state'],
        temperature_f=row['temperature_f'],
        temperature_c=row['temperature_c'],
        humidity_percent=row['humidity_percent'],
        description=row['description'],
        found=True
    )

@app.get("/search/", response_model=WeatherInfo)
async def search_city_query(city: str = Query(..., description="Nombre de la ciudad a buscar")):
    """
    Busca los datos meteorológicos de una ciudad específica (método alternativo con query param).
    
    - **city**: Nombre de la ciudad a buscar
    """
    return await search_city(city)

@app.get("/cities", response_model=CityList)
async def list_cities(state: Optional[str] = None, limit: int = Query(default=50, le=101)):
    """
    Lista todas las ciudades disponibles en la base de datos.
    
    - **state**: Filtrar por estado (opcional, ejemplo: 'CA', 'TX')
    - **limit**: Número máximo de ciudades a devolver (default: 50, max: 101)
    """
    if df_weather is None:
        raise HTTPException(status_code=503, detail="Datos meteorológicos no disponibles")
    
    if state:
        state_upper = state.upper().strip()
        filtered_df = df_weather[df_weather['state'] == state_upper]
        cities_list = filtered_df['city'].tolist()[:limit]
    else:
        cities_list = df_weather['city'].tolist()[:limit]
    
    return CityList(
        cities=cities_list,
        total=len(cities_list)
    )

@app.get("/states", response_model=dict)
async def list_states():
    """
    Lista todos los estados disponibles en la base de datos.
    """
    if df_weather is None:
        raise HTTPException(status_code=503, detail="Datos meteorológicos no disponibles")
    
    states = sorted(df_weather['state'].unique().tolist())
    return {
        "states": states,
        "total": len(states)
    }

@app.get("/weather/nearby", response_model=List[WeatherInfo])
async def get_nearby_cities(lat: float, lon: float, radius: int = Query(default=100, le=500)):
    """
    Busca ciudades cercanas a una ubicación específica.
    
    - **lat**: Latitud de la ubicación
    - **lon**: Longitud de la ubicación
    - **radius**: Radio de búsqueda en millas (default: 100, max: 500)
    """
    if df_weather is None:
        raise HTTPException(status_code=503, detail="Datos meteorológicos no disponibles")
    
    # Calcular distancia aproximada (fórmula simple)
    df_weather['distance'] = ((df_weather['latitude'] - lat)**2 + 
                              (df_weather['longitude'] - lon)**2)**0.5
    
    # Filtrar por radio (aproximación: 1 grado ≈ 69 millas)
    nearby = df_weather[df_weather['distance'] * 69 <= radius].sort_values('distance')
    
    results = []
    for _, row in nearby.head(10).iterrows():
        results.append(WeatherInfo(
            city=row['city'],
            state=row['state'],
            temperature_f=row['temperature_f'],
            temperature_c=row['temperature_c'],
            humidity_percent=row['humidity_percent'],
            description=row['description'],
            found=True
        ))
    
    return results

@app.get("/stats", response_model=dict)
async def get_statistics():
    """
    Devuelve estadísticas generales de los datos meteorológicos.
    """
    if df_weather is None:
        raise HTTPException(status_code=503, detail="Datos meteorológicos no disponibles")
    
    return {
        "total_cities": len(df_weather),
        "total_states": df_weather['state'].nunique(),
        "temperature_stats": {
            "min_f": float(df_weather['temperature_f'].min()),
            "max_f": float(df_weather['temperature_f'].max()),
            "avg_f": round(float(df_weather['temperature_f'].mean()), 1),
            "min_c": float(df_weather['temperature_c'].min()),
            "max_c": float(df_weather['temperature_c'].max()),
            "avg_c": round(float(df_weather['temperature_c'].mean()), 1)
        },
        "humidity_stats": {
            "min_percent": int(df_weather['humidity_percent'].min()),
            "max_percent": int(df_weather['humidity_percent'].max()),
            "avg_percent": round(float(df_weather['humidity_percent'].mean()), 1)
        }
    }

def run_server(host: str = "0.0.0.0", port: int = 8000):
    """Ejecuta el servidor FastAPI con Uvicorn."""
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    run_server()
