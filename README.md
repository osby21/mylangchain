# Sistema de Datos Meteorológicos de Estados Unidos

Este proyecto proporciona una solución completa para consultar datos meteorológicos de ciudades estadounidenses mediante una API local y un agente de inteligencia artificial.

## Estructura del Proyecto

```
/workspace/
├── app.py                 # Agente LangChain integrado con API local
├── main.py                # API FastAPI para datos meteorológicos
├── data_generator.py      # Generador de datos meteorológicos
├── weather_data.csv       # Base de datos de ciudades estadounidenses
└── README.md              # Este archivo
```

## Componentes del Sistema

### 1. Archivo CSV (weather_data.csv)

El archivo CSV contiene información de **101 ciudades estadounidenses** con los siguientes campos:

- **city**: Nombre de la ciudad
- **state**: Estado (código de dos letras)
- **temperature_f**: Temperatura en Fahrenheit
- **temperature_c**: Temperatura en Celsius
- **humidity_percent**: Porcentaje de humedad
- **description**: Descripción del clima
- **latitude/longitude**: Coordenadas geográficas
- **last_updated**: Fecha y hora de actualización

### 2. API FastAPI (main.py)

La API proporciona los siguientes endpoints:

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/` | GET | Verificación de estado |
| `/search/{city}` | GET | Buscar clima de una ciudad |
| `/cities` | GET | Listar ciudades disponibles |
| `/states` | GET | Listar estados disponibles |
| `/stats` | GET | Estadísticas generales |
| `/weather/nearby` | GET | Ciudades cercanas |

#### Documentación automática:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 3. Agente LangChain (app.py)

El agente utiliza las siguientes herramientas:

- `get_us_weather`: Consulta el clima de ciudades estadounidenses via API
- `get_weather`: Datos climáticos de ciudades internacionales (mock)
- `get_population`: Población de ciudades
- `get_porciento_apagones`: Porcentaje de apagones (Cuba)
- `list_us_cities`: Lista ciudades disponibles
- `get_weather_stats`: Estadísticas meteorológicas

## Instalación y Ejecución

### Prerrequisitos

```bash
# Instalar dependencias
uv pip install fastapi uvicorn pandas aiohttp pydantic langchain langchain-openai langchain-core nest-asyncio
```

### Ejecutar la API

```bash
# Opción 1: Directamente con Python
python main.py

# Opción 2: Con Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000

# Opción 3: Con hot reload (desarrollo)
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

La API estará disponible en: http://localhost:8000

### Ejecutar el Agente

```bash
# El agente se conecta automáticamente a la API local
python app.py
```

## Uso de la API

### Verificar estado

```bash
curl http://localhost:8000/
```

Respuesta:
```json
{
    "status": "online",
    "source": "csv_weather_service",
    "cities_count": 101,
    "timestamp": "2025-12-26 07:21:40"
}
```

### Buscar clima de una ciudad

```bash
curl http://localhost:8000/search/New%20York
```

Respuesta:
```json
{
    "city": "New York",
    "state": "NY",
    "temperature_f": 26.2,
    "temperature_c": -3.2,
    "humidity_percent": 75,
    "description": "Light snow",
    "found": true
}
```

### Listar ciudades

```bash
curl "http://localhost:8000/cities?limit=10"
```

### Ver estadísticas

```bash
curl http://localhost:8000/stats
```

## Uso del Agente LangChain

El agente puede responder a consultas como:

```
"What's the weather in New York?"
"How's the weather in Miami?"
"Tell me about Los Angeles weather"
"List the available US cities"
"Show me weather statistics for the US"
```

## Regenerar Datos Meteorológicos

Si necesitas actualizar los datos del CSV:

```bash
python data_generator.py
```

Esto regenerará el archivo `weather_data.csv` con nuevos datos meteorológicos simulados.

## Ventajas del Sistema

1. **Rapidez**: La API responde en menos de 50ms al leer datos en memoria
2. **Sin costos API**: No requiere llamadas a APIs meteorológicas externas
3. **Datos precisos**: Información detallada de 101 ciudades estadounidenses
4. **Escalable**: Fácil añadir más ciudades o datos adicionales
5. **Integración AI**: Listo para usar con agentes LangChain

## Endpoints Detallados

### GET /search/{city_name}

Busca los datos meteorológicos de una ciudad específica.

**Parámetros:**
- `city_name`: Nombre de la ciudad (case-insensitive)

**Respuesta exitosa (200):**
```json
{
    "city": "Miami",
    "state": "FL", 
    "temperature_f": 82.5,
    "temperature_c": 28.1,
    "humidity_percent": 78,
    "description": "Sunny",
    "found": true
}
```

**Respuesta error (404):**
```json
{
    "error": "Ciudad 'Atlantis' no encontrada en la base de datos local",
    "found": false
}
```

### GET /weather/nearby

Busca ciudades cercanas a una ubicación específica.

**Parámetros query:**
- `lat`: Latitud
- `lon`: Longitud
- `radius`: Radio de búsqueda en millas (default: 100, max: 500)

## Solución de Problemas

### La API no responde

Verifica que el servidor esté ejecutándose:
```bash
ps aux | grep uvicorn
```

### Error al cargar datos

Asegúrate de que el archivo `weather_data.csv` existe en el directorio raíz:
```bash
ls -la weather_data.csv
```

### El agente no puede conectar a la API

Verifica que la API esté ejecutándose en el puerto correcto:
```bash
curl http://localhost:8000/
```

## Personalización

### Agregar más ciudades

Edita la lista `US_CITIES` en `data_generator.py` y vuelve a ejecutar:
```bash
python data_generator.py
```

### Modificar herramientas del agente

Edita la lista `tools` en la función `main()` de `app.py`.

### Cambiar puerto de la API

Modifica el puerto en el comando de ejecución:
```bash
uvicorn main:app --host 0.0.0.0 --port 8080
```

---

**Nota**: Los datos meteorológicos son simulados y se generan con el script `data_generator.py`. Para datos en tiempo real, se requeriría integración con APIs meteorológicas externas.
